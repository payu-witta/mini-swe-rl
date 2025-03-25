import argparse
import json
import textwrap
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from scripts.analyze import FILES, LABELS, POPULATIONS

NAMES = {"base": "Base", "base_single": "Base, single-turn", "base_noexample": "Base, no example", "rft_s0": "RFT",
         "rft_s0_single": "RFT, single-turn", "grpo_multi_s0": "GRPO A", "grpo_multi_s0_single": "GRPO A, single-turn",
         "grpo_multi_s0_noexample": "GRPO A, no example", "grpo_multi_s0_counts": "GRPO A, counts only",
         "grpo_single_s0": "Single-turn GRPO", "grpo_submit_s0": "Option B", "rft_single_s0": "RFT trained single-turn",
         "distill7b_single_s0": "Distilled from 7B", "grpo_single_s1": "Single-turn GRPO, seed 1",
         "grpo_single_mean": "Single-turn GRPO, seed mean", "grpo_submit_s1": "Option B, seed 1"}
RUNS = {"grpo_multi_s0": "multi_s0", "grpo_single_s0": "single_s0", "grpo_submit_s0": "submit_s0"}
BASES = ["base", "base_single", "base_noexample"]
MAIN = ["base_single", "base_noexample", "rft_s0", "grpo_multi_s0", "grpo_single_s0", "grpo_submit_s0"]
GAIN_PAIRS = ["grpo_multi_s0 vs base_noexample", "grpo_submit_s0 vs grpo_multi_s0", "grpo_multi_s0_counts vs grpo_multi_s0"]
POOLED = {"recovery": "Recovery", "attempt": "Attempt rate", "recovery_given_attempt": "Recovery after an attempt"}
ENDS = ["Solved, submitted", "Solved, not submitted", "Unsolved, submitted", "Unsolved, not submitted"]
MODEL_COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
MARKERS = "osD^vPX"
PART_COLORS = ["#008a17", "#6a4ce2", "#ec4647", "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#8a8a8a"]
ACTIONS = {"writes": "Write", "tests": "Test run", "invalid": "Invalid reply", "submit": "Submit"}
GAINS = {"first_write": "First write", "retention": "Retention", "recovery": "Recovery"}
OUTCOMES = ["solved", "visible_pass", "wrong_partial", "wrong_zero", "unchanged", "prompt_example", "no_write", "syntax_error", "context"]
INK, MUTED, GRID, AXIS, BAND = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#f4f4f4"


def save(fig, out, name, title, sub, handles=()):
    w, h = fig.get_size_inches()
    fig.text(0.12 / w, 1 - 0.08 / h, title, va="top", fontsize=12, fontweight="bold")
    fig.text(0.12 / w, 1 - 0.34 / h, sub, va="top", color=MUTED)
    if handles:
        fig.legend(handles=handles, loc="outside lower center", ncols=min(len(handles), 5))
    fig.get_layout_engine().set(rect=(0, 0, 1, 1 - 0.6 / h), wspace=0.04)
    fig.savefig(out / name)
    plt.close(fig)


def dots(ax, groups, look):
    w = 0.8 / len(look)
    for x, (_, vals) in enumerate(groups):
        for i, (m, s) in enumerate(look.items()):
            if m not in vals:
                continue
            v, lo, hi, alt = vals[m]
            cx = x - 0.4 + w * (i + 0.5) - (0 if alt is None else 0.15 * w)
            ax.errorbar(cx, 100 * v, yerr=[[100 * (v - lo)], [100 * (hi - v)]], ls="", ms=7, mec="white", mew=1, elinewidth=1.5, **s)
            if alt is not None:
                ax.plot(cx + 0.4 * w, 100 * alt, s["marker"], ms=4.5, mfc="white", mec=s["color"], mew=1.2)
    ax.set_xticks(range(len(groups)), [textwrap.fill(g, 10, break_long_words=False) for g, _ in groups])
    ax.set_xlim(-0.5, len(groups) - 0.5)
    ax.set_ylim(0, 100)
    ax.grid(axis="x", visible=False)


def multi_turn(files):
    return any(files[f]["turns"] > 1 for f in FILES if f in files)


def ends(d):
    solved, both, sub = d["solve"], d["submitted_solve"], d["submit"]
    return [100 * v for v in (both, solved - both, sub - both, 1 - solved - sub + both)]


def val_curves(runs, look, out):
    fig, ax = plt.subplots(figsize=(6.4, 4), layout="constrained")
    for m, path in runs.items():
        rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
        x, y = [r["step"] for r in rows], [100 * r["solve"] for r in rows]
        ax.plot(x, y, lw=2, ms=7, mec="white", mew=1.2, **look[m])
        ax.annotate(f"{y[-1]:.1f}", (x[-1], y[-1]), xytext=(7, 0), textcoords="offset points", va="center")
        ax.set_xticks(x)
    ax.margins(x=0.12)
    ax.set_ylim(0, 100)
    ax.set_xlabel("Training step")
    ax.set_ylabel("Val solve rate (%)")
    handles = [Line2D([], [], lw=2, ms=7, mec="white", mew=1.2, **look[m]) for m in runs]
    sub = "All 193 val tasks, 1 episode per task, each run under its own training prompt"
    save(fig, out, "val_curve.png", "Val solve rate during training", sub, handles)


def solve_by_file(models, alt, look, sub, out, name="solve_by_file.png", title="Solve rate by test file"):
    groups = [(LABELS[f], {m: (d[f]["solve"], *d[f]["ci"]["solve"], alt and alt[m][f]["solve"]) for m, d in models.items() if m in look and f in d})
              for f in FILES]
    fig, ax = plt.subplots(figsize=(max(8, 0.9 * len(look) + 2), 4.4), layout="constrained")
    dots(ax, groups, look)
    ax.set_ylabel("Solve rate (%) with 95% CI")
    handles = [Line2D([], [], ls="", ms=7, **s) for s in look.values()]
    if alt:
        handles.append(Line2D([], [], ls="", marker="o", ms=4.5, mfc="white", mec=MUTED, mew=1.2, label="Same model on all tasks"))
    save(fig, out, name, title, sub, handles)


def recovery(models, sub, out):
    styles = {k: {"label": v, "color": MODEL_COLORS[i], "marker": MARKERS[i]} for i, (k, v) in enumerate(POOLED.items())}
    groups = [(NAMES.get(m, m), {k: (*d["pooled"]["kodcode"][k][:3], None) for k in POOLED if d["pooled"]["kodcode"][k]})
              for m, d in models.items() if "pooled" in d]
    fig, ax = plt.subplots(figsize=(max(7, 1.1 * len(groups) + 1.5), 4.2), layout="constrained")
    dots(ax, groups, styles)
    ax.set_ylabel("Percent of episodes with a wrong first write")
    handles = [Line2D([], [], ls="", ms=7, **s) for s in styles.values()]
    sub = sub + ", three KodCode test files pooled, 95% CI over references"
    save(fig, out, "recovery.png", "After a wrong first write: second attempts and recovery", sub, handles)


def anytime(models, look, sub, out):
    fig, axes = plt.subplots(1, len(FILES), figsize=(2.4 * len(FILES), 3.7), sharey=True, layout="constrained", squeeze=False)
    for ax, f in zip(axes[0], FILES):
        for m, s in look.items():
            if f in models[m]:
                y = [100 * v for v in models[m][f]["anytime"]]
                ax.plot(range(1, len(y) + 1), y, lw=2, ms=5, mec="white", mew=0.8, **s)
                ax.set_xticks(range(1, len(y) + 1))
        ax.set_title(LABELS[f])
        ax.set_ylim(0, 100)
    axes[0][0].set_ylabel("Episodes with a hidden-correct file (%)")
    axes[0][len(FILES) // 2].set_xlabel("Turn")
    handles = [Line2D([], [], lw=2, ms=5, mec="white", mew=0.8, **s) for s in look.values()]
    save(fig, out, "anytime.png", "Share of episodes whose file is hidden-correct after each turn", sub, handles)


def stacked(models, look, sub, out, kind):
    acts = kind == "actions"
    labels = {"actions": list(ACTIONS.values()), "endings": ENDS}.get(kind) or [k.replace("_", " ") for k in OUTCOMES]
    fig, axes = plt.subplots(1, len(FILES), figsize=(2.4 * len(FILES), 1.7 + 0.3 * len(look)), sharex=True, sharey=True, layout="constrained", squeeze=False)
    for ax, f in zip(axes[0], FILES):
        for y, m in enumerate(look):
            d = models[m].get(f)
            if not d:
                continue
            if acts:
                vals = [d[k] for k in ACTIONS]
            elif kind == "endings":
                vals = ends(d)
            else:
                vals = [100 * d["solve"]] + [100 * d["failures"].get(k, {"episodes": 0})["episodes"] / d["episodes"] for k in OUTCOMES[1:]]
            left = 0
            for v, c in zip(vals, PART_COLORS):
                ax.barh(y, v, left=left, height=0.5, color=c, edgecolor="white", linewidth=1)
                left += v
            if acts:
                ax.text(left + 0.15, y, f"{left:.1f}", va="center")
        ax.set_title(LABELS[f])
        ax.grid(axis="y", visible=False)
    ax = axes[0][0]
    ax.set_yticks(range(len(look)), [s["label"] for s in look.values()])
    ax.invert_yaxis()
    ax.set_xlim(0, 9.6 if acts else 100)
    ax.set_xticks(range(0, 9, 2) if acts else range(0, 101, 25))
    axes[0][len(FILES) // 2].set_xlabel("Mean actions per episode" if acts else "Share of episodes (%)")
    titles = {"actions": "Mean actions per episode by type", "endings": "How episodes end: solved or not, submitted or not"}
    title = titles.get(kind, "How episodes end: solved share and failure categories")
    save(fig, out, f"{kind}.png", title, sub, [Patch(color=c, label=n) for c, n in zip(PART_COLORS, labels)])


def families(models, look, sub, out):
    panels = [[(f, k) for f in p for k in dict.fromkeys(k for d in models.values() if f in d for k in d[f]["families"])]
              for p in (["test_id", "test_heldout_ops"], ["humanevalfix"])]
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.4), sharey=True, width_ratios=[max(1, len(p)) for p in panels], layout="constrained")
    for ax, p in zip(axes, panels):
        groups = [(k, {m: (e[0], e[2], e[3], None) for m, d in models.items() if f in d for e in [d[f]["families"].get(k)] if e}) for f, k in p]
        dots(ax, groups, look)
        for f in dict.fromkeys(f for f, _ in p):
            xs = [x for x, (g, _) in enumerate(p) if g == f]
            ax.text((xs[0] + xs[-1]) / 2, 1.03, LABELS[f], transform=ax.get_xaxis_transform(), ha="center", fontsize=9.5)
            if f == "test_heldout_ops":
                ax.axvspan(xs[0] - 0.5, xs[-1] + 0.5, color=BAND, lw=0, zorder=0)
    axes[0].set_ylabel("Solve rate (%) with 95% CI")
    handles = [Line2D([], [], ls="", ms=7, **s) for s in look.values()]
    handles.append(Patch(color=BAND, label="Bug types held out from training"))
    save(fig, out, "families.png", "Solve rate by bug family", sub, handles)


def gain_split(pairs, sub, out):
    pairs = {p: pairs[p] for p in GAIN_PAIRS if p in pairs}
    if not pairs:
        return
    cols = min(3, len(pairs))
    rows = -(-len(pairs) // cols)
    fig, axes = plt.subplots(rows, cols, figsize=(4.4 * cols, 0.9 + 3.1 * rows), sharey=True, layout="constrained", squeeze=False)
    for ax, (pair, d) in zip(axes.flat, pairs.items()):
        for x, f in enumerate(FILES):
            if f not in d:
                continue
            lo = hi = 0
            for k, c in zip(GAINS, PART_COLORS):
                v = 100 * d[f]["split_gain"][k][0]
                ax.bar(x, v, bottom=hi if v >= 0 else lo, width=0.55, color=c, edgecolor="white", linewidth=1)
                hi, lo = hi + max(v, 0), lo + min(v, 0)
            ax.annotate(f"{hi + lo:+.1f}", (x, hi), xytext=(0, 3), textcoords="offset points", ha="center")
        ax.axhline(0, color=AXIS, lw=0.8)
        ax.set_xticks(range(len(FILES)), [textwrap.fill(LABELS[f], 10, break_long_words=False) for f in FILES])
        ax.set_title(" minus ".join(NAMES.get(m, m) for m in pair.split(" vs ")))
        ax.margins(y=0.12)
        ax.grid(axis="x", visible=False)
    for ax in axes.flat[len(pairs):]:
        ax.set_visible(False)
    for ax in axes[:, 0]:
        ax.set_ylabel("Solve rate difference (points)")
    title = "Solve rate difference between two models, split into three parts"
    save(fig, out, "gain_split.png", title, sub, [Patch(color=c, label=n) for c, n in zip(PART_COLORS, GAINS.values())])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--summary", default="results/summary.json")
    ap.add_argument("--runs", default="data/grpo")
    ap.add_argument("--out", default="results/figures")
    ap.add_argument("--population", default="clean", choices=list(POPULATIONS))
    args = ap.parse_args()
    plt.switch_backend("Agg")
    plt.rcParams.update({"font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"], "font.size": 9, "text.color": INK,
                         "axes.labelcolor": MUTED, "axes.edgecolor": AXIS, "axes.titlesize": 9.5, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.grid": True, "axes.axisbelow": True, "grid.color": GRID,
                         "grid.linewidth": 0.8, "xtick.color": MUTED, "ytick.color": MUTED, "xtick.major.size": 0,
                         "ytick.major.size": 0, "legend.frameon": False, "savefig.dpi": 200, "savefig.facecolor": "white"})
    summary = json.loads(Path(args.summary).read_text())
    pop = args.population
    models = summary[pop]["models"]
    look = {m: {"label": NAMES.get(m, m), "color": MODEL_COLORS[i % 8], "marker": MARKERS[i % 7]} for i, m in enumerate(models)}
    sub = "All tasks, as originally run" if pop == "all" else f"{pop.capitalize()} subset (code similarity to train below {POPULATIONS[pop]})"
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    pick = lambda names: {m: look[m] for m in names if m in look}
    multi = pick([m for m in models if multi_turn(models[m])])
    runs = {m: Path(args.runs) / r / "val.jsonl" for m, r in RUNS.items() if m in look}
    runs = {m: p for m, p in runs.items() if p.exists()}
    if runs:
        val_curves(runs, look, out)
    alt = None if pop == "all" else summary["all"]["models"]
    solve_by_file(models, alt, look, sub, out)
    solve_by_file(models, alt, pick(BASES), sub, out, "baselines.png", "The untrained model under its three protocols")
    anytime(models, multi, sub, out)
    stacked(models, multi, sub, out, "actions")
    stacked(models, multi, sub, out, "endings")
    recovery({m: models[m] for m in multi}, sub, out)
    families(models, pick(MAIN), sub, out)
    gain_split(summary[pop]["pairs"], sub, out)
    stacked(models, look, sub, out, "failures")


if __name__ == "__main__":
    main()
