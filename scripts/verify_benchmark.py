import argparse
import json
import sys
from pathlib import Path

from mswe.env import load_tasks
from mswe.rollout import solved
from mswe.sandbox import run_batch

FILES = ["train", "val", "test_id", "test_heldout_ops", "test_multi", "mbppplus", "humanevalfix"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="data/benchmark")
    ap.add_argument("--workers", type=int, default=None)
    args = ap.parse_args()
    root = Path(args.dir)
    report, bad = {}, []
    problems = {}
    for name in FILES:
        tasks = load_tasks(root / f"{name}.jsonl")
        problems[name] = {t["problem_id"] for t in tasks}
        ref = run_batch([dict(code=t["reference"], tests=t["hidden"], atol=t["atol"], timeout=t["timeout"]) for t in tasks], args.workers)
        bug = run_batch([dict(code=t["buggy"], tests=t["visible"], atol=t["atol"], timeout=10.0) for t in tasks], args.workers)
        ref_ok = [solved(r) for r in ref]
        bug_fails = [not solved(r) for r in bug]
        bad += [(name, t["id"], "reference fails hidden") for t, ok in zip(tasks, ref_ok) if not ok]
        bad += [(name, t["id"], "bug passes visible") for t, ok in zip(tasks, bug_fails) if not ok]
        ids = [t["id"] for t in tasks]
        if len(set(ids)) != len(ids):
            bad.append((name, "-", "duplicate task ids"))
        report[name] = {"tasks": len(tasks), "reference_passes_hidden": sum(ref_ok), "bug_fails_visible": sum(bug_fails)}
        print(name, report[name], flush=True)
    leak = problems["train"] & (problems["val"] | problems["test_id"] | problems["test_heldout_ops"] | problems["test_multi"])
    if leak:
        bad.append(("train", ",".join(sorted(leak)[:5]), "problem overlap with held-out splits"))
    report["train_heldout_overlap"] = len(leak)
    report["failures"] = bad[:50]
    (root / "verification.json").write_text(json.dumps(report, indent=1) + "\n")
    if bad:
        print(f"{len(bad)} verification failures, first: {bad[:3]}", flush=True)
        sys.exit(1)
    print("all tasks verified", flush=True)


if __name__ == "__main__":
    main()
