import argparse
import json
from pathlib import Path

from scripts.analyze import FILES, LABELS

BASES = {"base": "multi-turn with the example", "base_single": "single-turn", "base_noexample": "multi-turn without the example"}
VARIANTS = {"rft_s0_single"}
ROWS = [
    ("base", "Untrained, multi-turn with the example", None),
    ("base_single", "Untrained, single-turn", None),
    ("base_noexample", "Untrained, multi-turn without the example", None),
    ("rft_s0", "RFT, multi-turn", None),
    ("rft_s0_single", "RFT, single-turn prompt", None),
    ("rft_single_s0", "RFT trained single-turn", "W6"),
    ("grpo_multi_s0", "GRPO A, multi-turn", None),
    ("grpo_single_s0", "Single-turn GRPO", None),
    ("grpo_submit_s0", "Option B, multi-turn", None)
]
SAME = {"rft_s0": [("rft_s0_single", "base_single")], "rft_single_s0": [("rft_single_s0", "base_single")],
        "grpo_multi_s0": [("grpo_multi_s0_single", "base_single"), ("grpo_multi_s0_noexample", "base_noexample")],
        "grpo_single_s0": [("grpo_single_s0", "base_single")]}
NOT_RUN = ("Planned and not in the table: second and third training seeds of single-turn GRPO (not run), a second training seed of "
           "Option B (stopped at step 33 of 100, no adapter), and a model fine-tuned on solved episodes of a 7B model (trained, "
           "its evaluation stopped after two files). The runs were ended to finish the project. Every trained model here is one training run.")


def diff(pairs, a, b, f):
    if f"{a} vs {b}" in pairs:
        x = pairs[f"{a} vs {b}"][f]["solve"]
        return x["diff"], x["lo"], x["hi"]
    x = pairs[f"{b} vs {a}"][f]["solve"]
    return -x["diff"], -x["hi"], -x["lo"]


def lead(pairs, cands, f):
    out = [(*diff(pairs, a, b, f), b) for a, b in cands if f"{a} vs {b}" in pairs or f"{b} vs {a}" in pairs]
    return min(out) if out else None


def cell(v, lo, hi):
    return f"{100 * v:.1f} [{100 * lo:.1f}, {100 * hi:.1f}]"


def tables(summary, pop="clean", other="all"):
    m, o = summary[pop]["models"], summary[other]["models"]
    lines = [f"Solve rate, {pop} subset with the 95% interval over tasks, all-task value in brackets", "",
             "| model | " + " | ".join(LABELS[f] for f in FILES) + " |", "|---" * (len(FILES) + 1) + "|"]
    for name, label, slot in ROWS:
        if name in m:
            cells = [f"{cell(m[name][f]['solve'], *m[name][f]['ci']['solve'])} ({100 * o[name][f]['solve']:.1f})" for f in FILES]
        else:
            cells = [f"pending {slot}" if slot else "not run"] * len(FILES)
        lines.append(f"| {label} | " + " | ".join(cells) + " |")
    lines += ["", NOT_RUN, "", f"Lead over the untrained model, points, {pop} subset with the 95% paired interval, all-task value in brackets.",
              "System-level: the trained model as evaluated, minus the untrained model under each of its three protocols, smallest of the three.",
              "Same-protocol: both models under one prompt other than the original multi-turn one, smallest over the prompts measured.", "",
              "| model | lead | " + " | ".join(LABELS[f] for f in FILES) + " |", "|---" * (len(FILES) + 2) + "|"]
    for name, label, slot in ROWS:
        if name in BASES or name in VARIANTS:
            continue
        for kind, cands in (("system-level", [(name, b) for b in BASES]), ("same-protocol", SAME.get(name, []))):
            if name not in m:
                cells = [f"pending {slot}" if slot else "not run"] * len(FILES)
            elif not cands:
                cells = ["not measured"] * len(FILES)
            else:
                cells = []
                for f in FILES:
                    x, y = lead(summary[pop]["pairs"], cands, f), lead(summary[other]["pairs"], cands, f)
                    cells.append(f"{cell(*x[:3])} vs {x[3]} ({100 * y[0]:.1f})" if x else "not measured")
            lines.append(f"| {label} | {kind} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--summary", default="results/summary.json")
    ap.add_argument("--out", default="results/headline.md")
    args = ap.parse_args()
    summary = json.loads(Path(args.summary).read_text())
    text = "# Headline table\n\n" + tables(summary) + "\n" + tables(summary, "strict", "all")
    Path(args.out).write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
