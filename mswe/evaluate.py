import argparse
import json
import time
from pathlib import Path

from mswe.env import load_tasks
from mswe.rollout import engine, lora_request, rollout, sampler


def count_lines(path):
    with open(path, encoding="utf-8") as f:
        return sum(1 for _ in f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="Qwen/Qwen2.5-Coder-1.5B-Instruct")
    ap.add_argument("--adapter", default=None)
    ap.add_argument("--tasks", nargs="+", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--out", default="runs/eval")
    ap.add_argument("--k", type=int, default=4)
    ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--top-p", type=float, default=0.95)
    ap.add_argument("--mode", default="multi", choices=["multi", "single"])
    ap.add_argument("--feedback", default="full", choices=["full", "counts"])
    ap.add_argument("--no-example", action="store_true")
    ap.add_argument("--max-turns", type=int, default=8)
    ap.add_argument("--max-tokens", type=int, default=1024)
    ap.add_argument("--max-len", type=int, default=8192)
    ap.add_argument("--gpu-mem", type=float, default=0.85)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--save-tokens", default="none", choices=["none", "solved", "all"])
    ap.add_argument("--grade-writes", action="store_true")
    args = ap.parse_args()

    out = Path(args.out) / args.name
    out.mkdir(parents=True, exist_ok=True)
    todo = []
    for path in args.tasks:
        tasks = load_tasks(path, args.limit)
        dst = out / f"{Path(path).stem}.jsonl"
        if dst.exists() and count_lines(dst) == len(tasks) * args.k:
            print(f"{dst} is complete, skipping", flush=True)
            continue
        todo.append((path, tasks, dst))
    if not todo:
        return
    (out / "config.json").write_text(json.dumps(vars(args), indent=1) + "\n")

    rank = json.loads((Path(args.adapter) / "adapter_config.json").read_text())["r"] if args.adapter else None
    llm = engine(args.model, args.max_len, args.gpu_mem, lora_rank=rank, seed=args.seed)
    tok = llm.get_tokenizer()
    gen = sampler(llm, args.temperature, args.top_p, lora_request(args.adapter, 0) if args.adapter else None)
    for path, tasks, dst in todo:
        t0 = time.time()
        eps = rollout([t for t in tasks for _ in range(args.k)], gen, tok, args.max_turns, args.max_tokens, args.max_len,
                      args.mode, args.feedback, grade_writes=args.grade_writes, example=not args.no_example)
        secs = time.time() - t0
        if args.save_tokens != "none":
            with open(out / f"{dst.stem}.tokens.jsonl", "w", encoding="utf-8") as f:
                for e in eps:
                    if args.save_tokens == "all" or e["solved"]:
                        f.write(json.dumps({"task_id": e["task_id"], "solved": e["solved"], "n_turns": e["n_turns"],
                                            "ids": e["ids"], "mask": e["mask"]}) + "\n")
        part = dst.with_suffix(".part")
        with open(part, "w", encoding="utf-8") as f:
            for e in eps:
                f.write(json.dumps({k: v for k, v in e.items() if k not in ("ids", "mask")}) + "\n")
        part.replace(dst)
        n = len(eps)
        row = {"name": args.name, "file": dst.stem, "tasks": len(tasks), "k": args.k,
               "solve": round(sum(e["solved"] for e in eps) / n, 4), "turns": round(sum(e["n_turns"] for e in eps) / n, 2),
               "invalid": round(sum(e["n_invalid"] for e in eps) / n, 3), "minutes": round(secs / 60, 1)}
        with open(out / "summary.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        print(json.dumps(row), flush=True)


if __name__ == "__main__":
    main()
