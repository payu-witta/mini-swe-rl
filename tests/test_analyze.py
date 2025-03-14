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

