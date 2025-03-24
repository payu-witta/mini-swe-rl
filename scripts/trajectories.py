import argparse
import json
import random
import re
from pathlib import Path

from scripts.analyze import CODES, EXAMPLE, load


def acts(e):
    return [t["action"] for t in e["turns"]]


def pattern(e):
    return "".join(CODES[a] for a in acts(e))


def first_wrong(e):
    w = [t for t in e["turns"] if t["action"] == "write"]
    return bool(w) and not w[0]["hidden_ok"]


def failing_run(e):
    return any(t["action"] == "run_tests" and "obs" in t and not re.search(r" 0 failed", t["obs"]) for t in e["turns"])


def overwrote_fix(e):
    w = [t for t in e["turns"] if t["action"] == "write"]
    fix = next((i for i, t in enumerate(w) if t["hidden_ok"]), None)
    return fix is not None and not e["solved"] and any(EXAMPLE in t["code"] for t in w[fix + 1:]) and EXAMPLE in e["final_code"]


def open_fence(e):
    code = e["final_code"].lstrip()
    return not e["solved"] and code.startswith("```") and code.count("```") == 1


RULES = [
    ("Option B writes, tests and submits", "grpo_submit_s0", lambda e: e["solved"] and pattern(e) == "WTS"),
    ("Option B recovers after a failing test run", "grpo_submit_s0", lambda e: e["solved"] and e["submitted"] and first_wrong(e) and failing_run(e)),
    ("Option B fails and submits", "grpo_submit_s0", lambda e: not e["solved"] and e["submitted"]),
    ("GRPO A adds a filler reply and then only runs the tests", "grpo_multi_s0", lambda e: e["solved"] and pattern(e) == "WITTTTTT"),
    ("The untrained model overwrites its fix with the prompt's example", "base", overwrote_fix),
    ("The untrained model without the example leaves a code fence open", "base_noexample", open_fence),
    ("GRPO A under counts-only feedback after a wrong first write", "grpo_multi_s0_counts", lambda e: not e["solved"] and first_wrong(e) and pattern(e) == "WITTTTTT")
]


def trim(text, lines=20, chars=1200):
    rows = text.strip("\n").splitlines()
    out = "\n".join(rows[:lines])[:chars]
    return out + ("\n[trimmed]" if len(out) < len(text.strip("\n")) else "")


def show(title, name, file, i, e):
    head = [f"## {title}", "", f"Model `{name}`, file `{file}`, task `{e['task_id']}`, episode {i % 4 + 1} of 4 (line {i + 1}). "
            f"Solved: {'yes' if e['solved'] else 'no'}. Submitted: {'yes' if e['submitted'] else 'no'}. Actions: {len(e['turns'])}.", ""]
    seen = None
    for n, t in enumerate(e["turns"], 1):
        key = (t["text"], re.sub(r"\d+ actions? left\.\s*$", "", t.get("obs", "")))
        if key == seen:
            head += [f"Turn {n}, {t['action'].replace('_', ' ')}: same reply and observation as the turn before.", ""]
            continue
        seen = key
        tag = f", hidden tests {'pass' if t['hidden_ok'] else 'fail'}" if t["action"] == "write" else ""
        head += [f"Turn {n}, {t['action'].replace('_', ' ')}{tag}. Reply:", "", *["    " + r for r in trim(t["text"]).splitlines()], ""]
        if t.get("obs"):
            head += ["Environment:", "", *["    " + r for r in trim(t["obs"], 12, 700).splitlines()], ""]
    return head


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--eval", default="results/eval")
    ap.add_argument("--similarity", default="results/similarity.jsonl")
    ap.add_argument("--file", default="test_id")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default="results/trajectories.md")
    args = ap.parse_args()
    clean = {r["task_id"] for r in map(json.loads, open(args.similarity, encoding="utf-8")) if r["similarity"] < 0.5}
    rng = random.Random(args.seed)
    lines = ["# Representative episodes", "",
             f"One episode per rule, drawn with `random.Random({args.seed})` from the episodes of `{args.file}` on the clean subset that match the rule, "
             "in file order, one draw per rule in the order below. Replies are cut at 20 lines and observations at 12 lines.", ""]
    for title, name, rule in RULES:
        eps = load(args.eval, name, args.file)
        hits = [(i, e) for i, e in enumerate(eps or []) if e["task_id"] in clean and rule(e)]
        lines.append(f"Rule: {title}. Matching episodes: {len(hits)}.")
        lines.append("")
        if hits:
            lines += show(title, name, args.file, *rng.choice(hits))
    Path(args.out).write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
