import argparse
import collections
import json
import math
import random
import time
from pathlib import Path

import torch

from mswe.policy import batches, collate, load_policy, token_logprobs


def select(paths, per_task, seed):
    by_task = collections.defaultdict(list)
    for p in paths:
        with open(p, encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                if r["solved"]:
                    by_task[r["task_id"]].append((r["ids"], r["mask"]))
    rng = random.Random(seed)
    out = []
    for k in sorted(by_task):
        rng.shuffle(by_task[k])
        out += by_task[k][:per_task]
    return out, len(by_task)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="Qwen/Qwen2.5-Coder-1.5B-Instruct")
    ap.add_argument("--data", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--per-task", type=int, default=2)
    ap.add_argument("--epochs", type=int, default=2)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--rank", type=int, default=32)
    ap.add_argument("--alpha", type=int, default=64)
    ap.add_argument("--micro-tokens", type=int, default=16384)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    if (out / "adapter" / "adapter_config.json").exists():
        print(f"{out}/adapter exists, skipping", flush=True)
        return
    torch.manual_seed(args.seed)
    data, n_tasks = select(args.data, args.per_task, args.seed)
    print(f"{len(data)} trajectories from {n_tasks} tasks", flush=True)
    (out / "config.json").write_text(json.dumps(dict(vars(args), examples=len(data), tasks=n_tasks), indent=1) + "\n")

    model = load_policy(args.model, args.rank, args.alpha)
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=args.lr, weight_decay=0.0)
    per_epoch = math.ceil(len(data) / args.batch)
    total, warm = per_epoch * args.epochs, max(1, per_epoch * args.epochs // 30)
    rng = random.Random(args.seed)
    step = 0
    log = open(out / "metrics.jsonl", "w", encoding="utf-8")
    for epoch in range(args.epochs):
        order = list(range(len(data)))
        rng.shuffle(order)
        for b in range(per_epoch):
            t0 = time.time()
            seqs = [data[i] for i in order[b * args.batch:(b + 1) * args.batch]]
            n_tok = sum(sum(m[1:]) for _, m in seqs)
            frac = step / total
            lr = args.lr * (step + 1) / warm if step < warm else args.lr * 0.5 * (1 + math.cos(math.pi * frac))
            for g in opt.param_groups:
                g["lr"] = lr
            model.train()
            opt.zero_grad(set_to_none=True)
            loss_sum = 0.0
            for mb in batches([len(s[0]) for s in seqs], args.micro_tokens):
                ids, attn, mask = collate([seqs[j] for j in mb], "cuda")
                logp, _, _ = token_logprobs(model, ids, attn, mask)
                loss = -logp.sum() / n_tok
                loss.backward()
                loss_sum += loss.item()
            gn = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0).item()
            opt.step()
            step += 1
            row = {"step": step, "epoch": epoch, "loss": round(loss_sum, 4), "grad_norm": round(gn, 3), "lr": lr,
                   "tokens": n_tok, "secs": round(time.time() - t0, 1)}
            log.write(json.dumps(row) + "\n")
            log.flush()
            if step % 10 == 0 or step == total:
                print(json.dumps(row), flush=True)
        model.save_pretrained(out / f"adapter_epoch{epoch + 1}")
    model.save_pretrained(out / "adapter")
    print("done", flush=True)


if __name__ == "__main__":
    main()
