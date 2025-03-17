import pytest

from mswe.env import BLOCK_RE, SYSTEM
from scripts import analyze as an

REF = 'def f(x):\n    """Add one."""\n    return x + 1\n'
BUGGY = 'def f(x):\n    """Add one."""\n    return x - 1\n'
TASK = {"id": "t", "split": "val", "source": "kodcode", "problem_id": "p", "entry": "f", "prompt": "add one to x",
        "visible": [{"call": "f(123456789)", "expected": "123456790"}], "reference": REF, "buggy": BUGGY}
NAMES = {"T": "run_tests", "I": "invalid", "S": "submit"}


def ep(task, acts, code=REF, visible=None, passed=0, reason=None):
    turns = [{"action": "write", "hidden_ok": a == "W", "same": False} if a in "Ww" else {"action": NAMES[a]} for a in acts]
    oks = [t["hidden_ok"] for t in turns if t["action"] == "write"]
    solved = bool(oks) and oks[-1]
    return {"task_id": task, "family": "arith", "solved": solved, "visible_solved": solved if visible is None else visible,
            "submitted": acts.endswith("S"), "end_reason": reason or ("submit" if acts.endswith("S") else "max_turns"),
            "n_turns": len(turns), "n_tests": acts.count("T"), "n_writes": len(oks), "n_invalid": acts.count("I"),
            "gen_tokens": 0, "unchanged": False, "hidden_passed": passed, "final_code": code, "turns": turns}


def test_holm_matches_a_hand_computation():
    assert an.holm([0.01, 0.04, 0.03, 0.005, 0.5]) == pytest.approx([0.04, 0.09, 0.09, 0.025, 0.5])
    assert an.holm([0.4, 0.6]) == pytest.approx([0.8, 0.8])


def test_singleton_groups_reproduce_the_task_bootstrap():
    v = [0.0, 0.25, 0.5, 1.0, 1.0, 0.75, 0.0]
    assert an.bootstrap(v, n=500, groups=list(range(len(v)))) == pytest.approx(an.bootstrap(v, n=500))


def test_cluster_bootstrap_is_wider_when_tasks_repeat_inside_clusters():
    v = [0.0, 0.0, 1.0, 1.0] * 20
    groups = [i // 2 for i in range(len(v))]
    _, lo, hi = an.bootstrap(v, n=2000)
    _, glo, ghi = an.bootstrap(v, n=2000, groups=groups)
    assert ghi - glo > 1.2 * (hi - lo)


def test_paired_separates_a_shift_from_a_symmetric_difference():
    up = an.paired({i: 1.0 for i in range(20)}, {i: 0.0 for i in range(20)}, n=2000)
    assert up["diff"] == 1.0 and up["p"] < 0.002 and up["tasks"] == 20
    flat = an.paired({i: float(i % 2) for i in range(20)}, {i: float(1 - i % 2) for i in range(20)}, n=2000)
    assert flat["diff"] == 0.0 and flat["p"] == 1.0


def test_paired_flips_whole_clusters():
    a, b = {i: 1.0 for i in range(8)}, {i: 0.0 for i in range(8)}
    out = an.paired(a, b, n=2000, groups={i: i // 4 for i in range(8)})
    assert out["units"] == 2 and out["p"] > 0.4


def test_unpaired_compares_two_independent_samples():
    same = an.unpaired([0.0, 1.0] * 10, [1.0, 0.0] * 10, n=2000)
    assert same["diff"] == 0.0 and same["p"] == 1.0
    apart = an.unpaired([1.0] * 15, [0.0] * 15, n=2000)
    assert apart["diff"] == 1.0 and apart["lo"] == 1.0 and apart["p"] < 0.002


def test_metrics_separate_first_write_retention_and_recovery():
    eps = [ep("a", "WS"), ep("a", "Ww"), ep("b", "wTW"), ep("b", "wW"), ep("c", "wTw"), ep("c", "TTT")]
    m = an.metrics(eps)
    assert m["solve"] == pytest.approx(3 / 6)
    assert m["submitted_solve"] == pytest.approx(1 / 6)
    assert m["submit_given_solved"] == pytest.approx(1 / 3)
    assert m["first_write_ok"] == pytest.approx(2 / 5)
    assert m["first_ok"] == pytest.approx(2 / 6)
    assert m["retention"] == pytest.approx(1 / 2)
    assert m["recovery"] == pytest.approx(2 / 3)
    assert m["recovery_tested"] == pytest.approx(1 / 3)
    assert m["no_write"] == pytest.approx(1 / 6)
    assert m["regressions"] == pytest.approx(1 / 6)
    assert m["turns"] == pytest.approx(15 / 6)


def test_later_writes_same_counts_rewrites_that_leave_the_file_as_it_is():
    e = ep("t", "wTwTw")
    e["turns"][2]["same"] = True
    assert an.metrics([e, ep("t", "W")])["later_writes_same"] == pytest.approx(1 / 2)
    assert an.EXAMPLE == BLOCK_RE.findall(SYSTEM)[-1].splitlines()[0]


def test_rates_give_one_value_per_task():
    eps = [ep("a", "WS"), ep("a", "Ww"), ep("b", "wTW"), ep("b", "TT")]
    assert an.by_task(eps, an.RATES["solve"]) == {"a": 0.5, "b": 0.5}
    assert an.by_task(eps, an.RATES["submitted_solve"]) == {"a": 0.5, "b": 0.0}
    assert an.by_task(eps, an.RATES["first_ok"]) == {"a": 1.0, "b": 0.0}
    assert an.by_task(eps, an.RATES["turns"]) == {"a": 2.0, "b": 2.5}


def test_matched_recovery_keeps_tasks_where_both_models_missed_the_first_write():
    a = [ep("x", "wW"), ep("x", "W"), ep("y", "W"), ep("y", "W")]
    b = [ep("x", "ww"), ep("x", "ww"), ep("y", "ww"), ep("y", "wW")]
    out = an.matched(a, b, lambda e: an.first_write(e) is False, n=200)
    assert (out["tasks"], out["a"], out["b"], out["diff"]) == (1, 1.0, 0.0, 1.0)
    assert an.matched(a[2:], b, lambda e: an.first_write(e) is False, n=200) is None


def test_failure_categories_follow_the_fixed_order():
    assert an.failure(ep("t", "TT", reason="context")) == "context"
    assert an.failure(ep("t", "TTI")) == "no_write"
    assert an.failure(ep("t", "w", code="def total(xs):\n    return sum(xs)\n"), TASK) == "prompt_example"
    assert an.failure(dict(ep("t", "w"), unchanged=True)) == "unchanged"
    assert an.failure(ep("t", "w", code="# same program\n" + BUGGY.replace("Add one.", "Subtract.")), TASK) == "unchanged"
    assert an.failure(ep("t", "w", code="def f(x:\n"), TASK) == "syntax_error"
    assert an.failure(ep("t", "w", code="def f(x):\n    return x\n", visible=True), TASK) == "visible_pass"
    assert an.failure(ep("t", "w", code="def f(x):\n    return x\n", passed=2), TASK) == "wrong_partial"
    assert an.failure(ep("t", "w", code="def f(x):\n    return x\n"), TASK) == "wrong_zero"


def test_failures_count_only_unsolved_episodes():
    out = an.failures([ep("t", "W"), ep("t", "wT", code=BUGGY), ep("t", "TT")], {"t": TASK})
    assert {k: v["episodes"] for k, v in out.items()} == {"no_write": 1, "unchanged": 1}
    assert out["unchanged"]["tested_last"] == 1.0


def test_same_as_reference_ignores_docstrings_and_comments():
    tasks = {"t": TASK}
    assert an.same_as_reference(ep("t", "W", code="def f(x):\n    # fixed\n    return x + 1\n"), tasks)
    assert not an.same_as_reference(ep("t", "W", code="def f(x):\n    return 1 + x\n"), tasks)
    assert not an.same_as_reference(ep("t", "w", code="def f(x:\n"), tasks)


def test_hardcoded_flags_a_visible_literal_missing_from_the_reference():
    tasks = {"t": TASK}
    assert an.hardcoded(ep("t", "w", code="def f(x):\n    if x == 123456789:\n        return 123456790\n"), tasks)
    assert not an.hardcoded(ep("t", "W"), tasks)


def test_clusters_link_same_entry_and_similar_prompts():
    one = "return the sum of all even numbers in the list given as input"
    two = "count how many distinct vowels appear in the given string of letters"
    tasks = [dict(TASK, id="a", problem_id="p1", entry="f", prompt=one), dict(TASK, id="b", problem_id="p2", entry="f", prompt=two),
             dict(TASK, id="c", problem_id="p3", entry="g", prompt=two + " please"), dict(TASK, id="d", problem_id="p4", entry="h", prompt="reverse the words of a sentence while keeping their order of letters"),
             dict(TASK, id="e", problem_id="p4", entry="h", prompt="reverse the words of a sentence while keeping their order of letters")]
    c = an.clusters(tasks)
    assert c["a"] == c["b"] == c["c"]
    assert c["d"] == c["e"] != c["a"]


def test_patterns_and_anytime_describe_the_action_sequence():
    eps = [ep("t", "wITW"), ep("t", "wITW"), ep("t", "WS")]
    assert an.patterns(eps)[0] == ("WITW", pytest.approx(2 / 3))
    assert an.anytime(eps, max_turns=4) == pytest.approx([1 / 3, 1 / 3, 1 / 3, 1.0])


def test_similarity_ignores_names_and_docstrings_and_reports_the_closest_train_task():
    twin = 'def g(value):\n    """Other words."""\n    return value + 1\n'
    other = "def h(xs):\n    total = 0\n    for x in xs:\n        if x % 2 == 0:\n            total += x\n    return total\n"
    train = [dict(TASK, id="far", reference=other), dict(TASK, id="twin", reference=twin), dict(TASK, id="twin2", reference=twin)]
    sim = an.similarity([TASK, dict(TASK, id="u", reference=other.replace("total", "acc").replace("== 0", "== 1"))], train)
    assert sim["t"] == (1.0, "twin")
    assert sim["u"][1] == "far" and 0.5 < sim["u"][0] < 1.0
    assert an.similarity([TASK], [dict(TASK, id="none", reference="LIMIT = 10\n")])["t"] == (0.0, None)


def test_shingles_keep_builtins_imports_and_attributes():
    a = an.shingles("import math\n\ndef f(xs):\n    return math.floor(len(xs) / 2)\n")
    b = an.shingles("import math\n\ndef g(items):\n    return math.floor(len(items) / 2)\n")
    c = an.shingles("import math\n\ndef g(items):\n    return math.ceil(max(items) / 2)\n")
    assert a == b and a != c


def test_reactions_count_the_action_after_a_visible_test_run():
    def run(obs):
        return {"action": "run_tests", "obs": obs}
    e = ep("t", "wTWTS")
    e["turns"][1] = run("Ran 3 visible tests: 1 passed, 2 failed.\nTest 1 FAILED")
    e["turns"][3] = run("Ran 3 visible tests: 3 passed, 0 failed.")
    late = ep("t", "wTT")
    late["turns"][1] = run("solution.py failed to load: NameError")
    r = an.reactions([e, late])
    assert (r["fail"]["runs"], r["fail"]["write"], r["fail"]["run_tests"]) == (2, 0.5, 0.5)
    assert (r["pass"]["runs"], r["pass"]["submit"]) == (1, 1.0)


def test_split_gain_assigns_the_gain_to_the_component_that_changed():
    b = [ep("x", "Ww"), ep("x", "W"), ep("y", "ww"), ep("y", "ww")]
    kept = [ep("x", "W"), ep("x", "W"), ep("y", "ww"), ep("y", "ww")]
    out = an.split_gain(kept, b, n=200)
    assert out["retention"][0] == pytest.approx(0.25)
    assert out["first_write"][0] == pytest.approx(0.0) and out["recovery"][0] == pytest.approx(0.0)
    mixed = [ep("x", "W"), ep("x", "W"), ep("y", "wW"), ep("y", "W")]
    out = an.split_gain(mixed, b, n=200)
    assert sum(v[0] for v in out.values()) == pytest.approx(1.0 - 0.25)
    assert all(v[0] > 0 for v in out.values())


def test_facts_describe_what_follows_the_first_write():
    f = an.facts(ep("t", "wIS"), "test_id")
    assert (f["wrong"], f["direct"], f["tested"], f["attempt"], f["turns"]) == (True, True, False, False, 3)
    f = an.facts(ep("t", "TwTwS"), "test_id")
    assert (f["wrong"], f["direct"], f["tested"], f["attempt"], f["tests"]) == (True, False, True, True, 2)
    again = ep("t", "wTw")
    again["turns"][2]["same"] = True
    f = an.facts(again, "test_id")
    assert (f["attempt"], f["tested"], f["tested_last"]) == (False, True, False)
    f = an.facts(ep("t", "TS"), "test_id")
    assert (f["wrote"], f["wrong"]) == (False, False)
    f = an.facts(ep("t", "WS"), "mbppplus")
    assert (f["wrote"], f["wrong"], f["file"]) == (True, False, "mbppplus")


def test_among_pools_episodes_and_resamples_references():
    rows = [{"task_id": t, "solved": s, "turns": n} for t, s, n in (("a", True, 2), ("a", False, 8), ("b", True, 4), ("c", False, 8))]
    refs = {"a": "r1", "b": "r1", "c": "r2"}
    assert an.among(rows, "turns", refs, lambda r: r["solved"]) == (3.0, 3.0, 3.0, 2)
    v, lo, hi, n = an.among(rows, "solved", refs)
    assert (v, lo, n) == (0.5, 0.0, 4) and hi == pytest.approx(2 / 3)
    assert an.among(rows, "turns", refs, lambda r: r["turns"] > 8) is None


def test_reading_covers_the_registered_outcomes():
    assert an.reading(0.06, 0.01, 0.11) == "supported"
    assert an.reading(0.05, 0.001, 0.1) == "supported"
    assert an.reading(0.03, 0.01, 0.05) == "positive_below_size"
    assert an.reading(-0.04, -0.08, -0.001) == "reversed"
    assert an.reading(0.01, -0.03, 0.049) == "null_bounded"
    assert an.reading(0.03, -0.01, 0.07) == "null"
    assert an.reading(-0.03, -0.05, 0.0) == "null"


def test_pooled_uses_every_test_file_for_actions_and_the_kodcode_files_for_recovery():
    refs = {"a": "kodcode/1", "b": "kodcode/1", "c": "mbppplus/1"}
    rows = [an.facts(ep("a", "wTWS"), "test_id"), an.facts(ep("b", "wTw"), "test_multi"), an.facts(ep("c", "wS"), "mbppplus"),
            an.facts(ep("c", "WS"), "mbppplus")]
    out = an.pooled(rows, refs)
    t, k = out["tests"], out["kodcode"]
    assert (t["episodes"], t["references"]) == (4, 2)
    assert t["submit_given_solved"][0] == 1.0 and t["submit_given_solved"][3] == 2
    assert (t["turns"][0], t["turns_solved"][0], t["turns_unsolved"][0], t["tests"][0]) == (2.75, 3.0, 2.5, 0.5)
    assert t["tested_after_last_write"][0] == 0.0
    assert (k["tasks"], k["recovery"][0], k["recovery"][3]) == (2, 0.5, 2)
    assert (k["direct_submit"][0], k["tested_after_first_write"][0], k["attempt"][0]) == (0.0, 1.0, 1.0)
    assert (k["recovery_given_attempt"][0], k["recovery_not_direct"][0]) == (0.5, 0.5)
    direct = an.pooled([an.facts(ep("a", "wS"), "test_id"), an.facts(ep("a", "wTW"), "test_id")], refs)["kodcode"]
    assert (direct["direct_submit"][0], direct["recovery"][0], direct["recovery_not_direct"][0]) == (0.5, 0.5, 1.0)
    assert direct["recovery_not_direct"][3] == 1


def test_pooled_pair_matches_tasks_over_the_kodcode_files():
    refs = {"a": "kodcode/1", "b": "kodcode/2", "c": "kodcode/3", "d": "mbppplus/1"}
    a = [an.facts(ep("a", "wW"), "test_id"), an.facts(ep("b", "wW"), "test_multi"), an.facts(ep("c", "W"), "test_id"), an.facts(ep("d", "ww"), "mbppplus")]
    b = [an.facts(ep("a", "ww"), "test_id"), an.facts(ep("b", "wW"), "test_multi"), an.facts(ep("c", "ww"), "test_id"), an.facts(ep("d", "wW"), "mbppplus")]
    out = an.pooled_pair(a, b, refs)
    assert (out["diff"], out["tasks"], out["units"], out["a"], out["b"]) == (0.5, 2, 2, 1.0, 0.5)
    assert out["unmatched"] == pytest.approx(1.0 - 1 / 3)
    assert (out["lo"], out["hi"], out["reading"], out["unresolved"]) == (0.0, 1.0, "null", False)
    assert an.pooled_pair(a[2:], b, refs) is None


def test_pooled_pair_flags_a_matched_gain_with_an_unmatched_loss():
    refs = {"x": "kodcode/1", "y": "kodcode/2", "z": "kodcode/3"}
    a = [an.facts(ep("x", "wW"), "test_id")] + [an.facts(ep("y", "ww"), "test_id")] * 3
    b = [an.facts(ep("x", "ww"), "test_id")] + [an.facts(ep("z", "wW"), "test_id")] * 2
    out = an.pooled_pair(a, b, refs)
    assert (out["diff"], out["lo"], out["tasks"], out["reading"]) == (1.0, 1.0, 1, "supported")
    assert out["unmatched"] == pytest.approx(1 / 4 - 2 / 3) and out["unresolved"]


def test_tables_take_their_own_columns_and_number_format(capsys):
    assert an.fmt(0.5, 0.4, 0.6) == "50.0 [40.0, 60.0]"
    assert an.fmt(7.1, 7.05, 7.154, 1, 2) == "7.10 [7.05, 7.15]"
    an.table("Pooled", "model", [("base", ["1", "2"])], ["A", "B"])
    assert capsys.readouterr().out.splitlines()[3:] == ["| model | A | B |", "|---|---|---|", "| base | 1 | 2 |"]


def test_facts_keep_the_position_and_the_first_write():
    e = ep("t", "wTW")
    e["turns"][0]["code"] = "x = 1\n"
    e["turns"][2]["code"] = "x = 2\n"
    f = an.facts(e, "test_id", 5)
    g = an.facts(dict(e, turns=e["turns"][:1]), "test_id", 6)
    assert (f["i"], f["first_ok"], g["i"]) == (5, False, 6) and f["first"] == g["first"] is not None
    assert an.facts(ep("t", "W"), "test_id")["first_ok"] and an.facts(ep("t", "W"), "test_id")["first"] is None
    assert an.facts(ep("t", "TT"), "test_id")["first"] is None


def test_equivalence_reads_an_interval_against_the_margin():
    assert an.equivalence(-0.02, 0.03) == "equivalent"
    assert an.equivalence(0.01, 0.04) == "equivalent_positive"
    assert an.equivalence(-0.04, -0.01) == "equivalent_negative"
    assert an.equivalence(0.01, 0.07) == "better"
    assert an.equivalence(-0.09, -0.02) == "worse"
    assert an.equivalence(-0.06, 0.02) == "inconclusive"
    assert an.equivalence(-0.05, 0.02) == "inconclusive"


def test_drop_names_the_four_recovery_outcomes():
    assert an.drop(-0.07, -0.11, -0.02) == "clear_drop"
    assert an.drop(-0.05, -0.08, -0.001) == "clear_drop"
    assert an.drop(-0.03, -0.05, -0.01) == "drop_below_size"
    assert an.drop(-0.02, -0.06, 0.01) == "no_drop_shown"
    assert an.drop(0.01, -0.02, 0.04) == "no_drop_shown"
    assert an.drop(0.04, 0.01, 0.08) == "rise"


def test_cross_sets_the_solve_rate_of_one_model_against_the_first_write_of_the_other():
    refs = {"a": "kodcode/1", "b": "kodcode/1", "c": "mbppplus/1"}
    single = [an.facts(ep("a", "W"), "test_id"), an.facts(ep("a", "w"), "test_id"), an.facts(ep("b", "W"), "test_multi"), an.facts(ep("c", "w"), "mbppplus")]
    multi = [an.facts(ep("a", "wTW"), "test_id"), an.facts(ep("a", "Ww"), "test_id"), an.facts(ep("b", "wTW"), "test_multi"), an.facts(ep("c", "TT"), "mbppplus")]
    out = an.cross(single, multi, refs)
    assert set(out) == {"test_id", "test_multi", "mbppplus", "kodcode"}
    assert (out["test_id"]["diff"], out["test_multi"]["diff"], out["mbppplus"]["diff"]) == (0.0, 1.0, 0.0)
    assert (out["kodcode"]["diff"], out["kodcode"]["tasks"], out["kodcode"]["units"], out["kodcode"]["reading"]) == (0.5, 2, 1, "better")
    assert out["test_id"]["reading"] == "equivalent"
    assert an.cross(single[:2], multi[2:], refs) == {}


def test_same_start_pairs_episodes_by_position_when_the_first_writes_agree():
    def row(task, acts, code, i, file="test_id"):
        e = ep(task, acts)
        e["turns"][0]["code"] = code
        return an.facts(e, file, i)
    refs = {"a": "kodcode/1", "b": "kodcode/2"}
    full = [row("a", "wTW", "x", 0), row("a", "wTw", "y", 1), row("b", "wTW", "z", 2), row("b", "WT", "ok", 3)]
    counts = [row("a", "wTw", "x", 0), row("a", "wTw", "y", 1), row("b", "wTW", "z", 2), row("b", "WT", "ok", 3)]
    out = an.same_start(counts, full, refs)
    assert (out["episodes"], out["same_first_write"], out["pairs"], out["units"]) == (4, 1.0, 3, 2)
    assert (out["diff"], out["a"], out["b"]) == (pytest.approx(-1 / 3), pytest.approx(1 / 3), pytest.approx(2 / 3))
    assert (out["lo"], out["hi"], out["reading"]) == (-0.5, 0.0, "no_drop_shown")
    assert an.same_start([row("a", "wTw", "other", 0)] + counts[1:], full, refs) == {"episodes": 4, "same_first_write": 0.75}
    assert an.same_start(counts, [], refs) is None
    assert an.same_start([row("a", "wTw", "x", 0, "mbppplus")], [row("a", "wTW", "x", 0, "mbppplus")], refs) is None
    assert an.same_start([an.facts(ep("a", "wT"), "test_id", 0)], [an.facts(ep("a", "wT"), "test_id", 0)], refs) == {"episodes": 1, "same_first_write": 0.0}
