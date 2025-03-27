from scripts import headline as hl
from scripts.analyze import FILES


def model(v):
    return {f: {"solve": v, "ci": {"solve": [v - 0.05, v + 0.05]}} for f in FILES}


def pair(d):
    return {f: {"solve": {"diff": d, "lo": d - 0.04, "hi": d + 0.04}} for f in FILES}


def summary():
    models = {"base": model(0.2), "base_single": model(0.4), "base_noexample": model(0.38), "grpo_multi_s0": model(0.73),
              "grpo_multi_s0_single": model(0.68), "grpo_multi_s0_noexample": model(0.72), "grpo_submit_s0": model(0.85)}
    pairs = {"grpo_multi_s0 vs base": pair(0.53), "grpo_multi_s0 vs base_single": pair(0.33), "base_noexample vs grpo_multi_s0": pair(-0.35),
             "grpo_multi_s0_single vs base_single": pair(0.28), "grpo_multi_s0_noexample vs base_noexample": pair(0.34),
             "grpo_submit_s0 vs base": pair(0.65), "grpo_submit_s0 vs base_single": pair(0.45), "grpo_submit_s0 vs base_noexample": pair(0.47)}
    return {p: {"models": models, "pairs": pairs} for p in ("clean", "all", "strict")}


def test_diff_flips_a_pair_stored_the_other_way_round():
    pairs = summary()["clean"]["pairs"]
    d, lo, hi = hl.diff(pairs, "grpo_multi_s0", "base_noexample", "test_id")
    assert (round(d, 2), round(lo, 2), round(hi, 2)) == (0.35, 0.31, 0.39)


def test_lead_takes_the_smallest_difference_and_names_its_baseline():
    pairs = summary()["clean"]["pairs"]
    assert hl.lead(pairs, [("grpo_multi_s0", b) for b in hl.BASES], "test_id")[3] == "base_single"
    assert hl.lead(pairs, hl.SAME["grpo_multi_s0"], "test_id")[3] == "base_single"
    assert hl.lead(pairs, [("grpo_single_s1", "base_single")], "test_id") is None


def test_tables_mark_missing_runs_and_unmeasured_leads():
    text = hl.tables(summary())
    assert "| GRPO A, multi-turn | system-level | 33.0 [29.0, 37.0] vs base_single (33.0) |" in text
    assert "| GRPO A, multi-turn | same-protocol | 28.0 [24.0, 32.0] vs base_single (28.0) |" in text
    assert "| Option B, multi-turn | same-protocol | not measured |" in text
    assert "| RFT trained single-turn | system-level | pending W6 |" in text
    assert "| RFT, multi-turn | " + " | ".join(["not run"] * len(FILES)) + " |" in text
    assert hl.NOT_RUN in text
    assert "| RFT, single-turn prompt | system-level |" not in text
