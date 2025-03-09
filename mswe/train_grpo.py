import argparse
import json
import os
import random
import shutil
import statistics
import time
from pathlib import Path

import torch

from mswe.env import load_tasks
from mswe.policy import batches, collate, load_policy, per_token, token_logprobs
from mswe.rollout import engine, lora_request, rollout, sampler


TURN_BONUS = 0.02


def reward(e, kind, max_turns):
    if kind == "solved":
        return float(e["solved"])
    paid = e["solved"] and e["submitted"]
    return 1.0 + TURN_BONUS * (max_turns - e["n_turns"]) if paid else 0.0


def advantages(rewards, group, scale=True, floor=0.0):
    out = []
    for i in range(0, len(rewards), group):
        g = rewards[i:i + group]
        mean = sum(g) / len(g)
        std = statistics.pstdev(g)
        out += [0.0 if std == 0 else (r - mean) / (max(std, floor) if scale else 1.0) for r in g]
    return out


def task_batch(tasks, step, size, seed):
    n = len(tasks)
    out = []
    for k in range(step * size, (step + 1) * size):
        epoch, pos = divmod(k, n)
        order = list(range(n))
        random.Random(seed * 100003 + epoch).shuffle(order)
        out.append(tasks[order[pos]])
    return out


def policy_step(model, opt, eps, adv, args):
    keep = [i for i, a in enumerate(adv) if a != 0.0]
    stats = {"loss": 0.0, "entropy": 0.0, "kl": 0.0, "train_seqs": len(keep), "train_tokens": 0}
    if not keep:
        return stats
    seqs = [(eps[i]["ids"], eps[i]["mask"]) for i in keep]
    n_tok = sum(sum(m[1:]) for _, m in seqs)
    model.train()
    opt.zero_grad(set_to_none=True)
    for mb in batches([len(s[0]) for s in seqs], args.micro_tokens):
        ids, attn, mask = collate([seqs[j] for j in mb], "cuda")
        a = torch.tensor([adv[keep[j]] for j in mb], device="cuda")
        logp, ent, sel = token_logprobs(model, ids, attn, mask)
        loss = -(per_token(a, sel) * logp).sum() / n_tok
        if args.kl > 0:
            with torch.no_grad(), model.disable_adapter():
                ref, _, _ = token_logprobs(model, ids, attn, mask)
            d = ref - logp
            kl = (torch.exp(d) - d - 1).sum() / n_tok
            loss = loss + args.kl * kl
            stats["kl"] += kl.item()
        loss.backward()
        stats["loss"] += loss.item()
        stats["entropy"] += ent.sum().item() / n_tok
    stats["grad_norm"] = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0).item()
    opt.step()
    stats["train_tokens"] = n_tok
    return stats


def save_ckpt(model, opt, step, out):
    tmp, dst = out / "ckpt.tmp", out / "ckpt"
    shutil.rmtree(tmp, ignore_errors=True)
    model.save_pretrained(tmp / "adapter")
    torch.save({"opt": opt.state_dict(), "step": step}, tmp / "state.pt")
    shutil.rmtree(dst, ignore_errors=True)
    tmp.rename(dst)


def summarize(eps):
    n = len(eps)
    return {
        "solve": sum(e["solved"] for e in eps) / n,
        "turns": sum(e["n_turns"] for e in eps) / n,
        "tests": sum(e["n_tests"] for e in eps) / n,
        "writes": sum(e["n_writes"] for e in eps) / n,
        "invalid": sum(e["n_invalid"] for e in eps) / n,
        "submit": sum(e["submitted"] for e in eps) / n,
        "solve_submit": sum(e["solved"] and e["submitted"] for e in eps) / n,
        "gen_tokens": sum(e["gen_tokens"] for e in eps) / n
    }


def append(path, obj):
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj) + "\n")


def trim(path, keep):
    if path.exists():
        rows = [x for x in path.read_text(encoding="utf-8").splitlines() if keep(json.loads(x)["step"])]
        path.write_text("".join(x + "\n" for x in rows), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="Qwen/Qwen2.5-Coder-1.5B-Instruct")
    ap.add_argument("--train", default="data/benchmark/train.jsonl")
    ap.add_argument("--val", default="data/benchmark/val.jsonl")
    ap.add_argument("--out", required=True)
    ap.add_argument("--init-adapter", default=None)
    ap.add_argument("--steps", type=int, default=200)
    ap.add_argument("--tasks-per-step", type=int, default=16)
    ap.add_argument("--group", type=int, default=8)
    ap.add_argument("--lr", type=float, default=2e-5)
    ap.add_argument("--warmup", type=int, default=5)
    ap.add_argument("--rank", type=int, default=32)
    ap.add_argument("--alpha", type=int, default=64)
    ap.add_argument("--kl", type=float, default=0.0)
    ap.add_argument("--no-std", action="store_true")
    ap.add_argument("--reward", default="solved", choices=["solved", "submit"])
    ap.add_argument("--temperature", type=float, default=1.0)
    ap.add_argument("--mode", default="multi", choices=["multi", "single"])
    ap.add_argument("--max-turns", type=int, default=8)
    ap.add_argument("--max-tokens", type=int, default=1024)
    ap.add_argument("--max-len", type=int, default=8192)
    ap.add_argument("--micro-tokens", type=int, default=16384)
    ap.add_argument("--gpu-mem", type=float, default=0.35)
    ap.add_argument("--save-every", type=int, default=10)
    ap.add_argument("--keep-every", type=int, default=50)
    ap.add_argument("--eval-every", type=int, default=25)
    ap.add_argument("--eval-limit", type=int, default=200)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    live = Path(os.environ.get("TMPDIR", "/tmp")) / f"live_{out.name}"
    live.mkdir(parents=True, exist_ok=True)
    random.seed(args.seed)
    torch.manual_seed(args.seed)
    train, val = load_tasks(args.train), load_tasks(args.val, args.eval_limit)

    llm = engine(args.model, args.max_len, args.gpu_mem, lora_rank=args.rank, seed=args.seed)
    tok = llm.get_tokenizer()
    resume = (out / "ckpt" / "state.pt").exists()
    adapter = str(out / "ckpt" / "adapter") if resume else args.init_adapter
    model = load_policy(args.model, args.rank, args.alpha, adapter=adapter)
    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=args.lr, betas=(0.9, 0.99), weight_decay=0.0)
    start = 0
    if resume:
        state = torch.load(out / "ckpt" / "state.pt", map_location="cuda", weights_only=False)
        opt.load_state_dict(state["opt"])
        start = state["step"]
        print(f"resumed from step {start}", flush=True)
    else:
        (out / "config.json").write_text(json.dumps(vars(args), indent=1) + "\n")
    trim(out / "metrics.jsonl", lambda k: k <= start)
    trim(out / "val.jsonl", lambda k: k < start)
    trim(out / "samples.jsonl", lambda k: k < start)

    for step in range(start, args.steps):
        for g in opt.param_groups:
            g["lr"] = args.lr * min(1.0, (step + 1) / args.warmup)
        t0 = time.time()
        path = live / f"step{step}"
        model.save_pretrained(path)
        gen = sampler(llm, args.temperature, 1.0, lora_request(str(path), step))
        if step % args.eval_every == 0:
            veps = rollout(val, sampler(llm, 0.7, 0.95, lora_request(str(path), step)), tok, args.max_turns,
                           args.max_tokens, args.max_len, args.mode)
            append(out / "val.jsonl", {"step": step, **summarize(veps)})
            print(f"step {step} val solve {summarize(veps)['solve']:.3f}", flush=True)
        tasks = [t for t in task_batch(train, step, args.tasks_per_step, args.seed) for _ in range(args.group)]
        eps = rollout(tasks, gen, tok, args.max_turns, args.max_tokens, args.max_len, args.mode)
        t1 = time.time()
        rewards = [reward(e, args.reward, args.max_turns) for e in eps]
        floor = (args.group - 1) ** 0.5 / args.group if args.reward == "submit" else 0.0
        adv = advantages(rewards, args.group, scale=not args.no_std, floor=floor)
        groups = [rewards[i:i + args.group] for i in range(0, len(rewards), args.group)]
        stats = policy_step(model, opt, eps, adv, args)
        t2 = time.time()
        row = {"step": step + 1, **summarize(eps), **stats, "lr": opt.param_groups[0]["lr"],
               "reward": sum(rewards) / len(rewards),
               "mixed_groups": sum(0 < sum(r > 0 for r in g) < len(g) for g in groups) / len(groups),
               "rollout_s": round(t1 - t0, 1), "train_s": round(t2 - t1, 1)}
        append(out / "metrics.jsonl", row)
        print(json.dumps({k: round(v, 4) if isinstance(v, float) else v for k, v in row.items()}), flush=True)
        if step % 10 == 0:
            for e in (eps[0], max(eps, key=lambda e: e["solved"])):
                append(out / "samples.jsonl", {"step": step, **{k: v for k, v in e.items() if k not in ("ids", "mask")}})
        shutil.rmtree(path, ignore_errors=True)
        if (step + 1) % args.save_every == 0 or step + 1 == args.steps:
            save_ckpt(model, opt, step + 1, out)
        if (step + 1) % args.keep_every == 0 or step + 1 == args.steps:
            model.save_pretrained(out / f"adapter_step{step + 1}")

    final = live / f"step{args.steps}"
    model.save_pretrained(final)
    veps = rollout(val, sampler(llm, 0.7, 0.95, lora_request(str(final), args.steps)), tok, args.max_turns,
                   args.max_tokens, args.max_len, args.mode)
    append(out / "val.jsonl", {"step": args.steps, **summarize(veps)})
    print(f"done, final val solve {summarize(veps)['solve']:.3f}", flush=True)


if __name__ == "__main__":
    main()
