import os

import pytest

from mswe.sandbox import run_batch, run_tests

DOUBLE = "def f(x):\n    return x * 2\n"


def t(call, expected):
    return {"call": call, "expected": expected}


def test_pass_and_wrong_output():
    r = run_tests(DOUBLE, [t("f(2)", "4"), t("f(3)", "7")])
    assert r["load_error"] is None
    assert [x["ok"] for x in r["results"]] == [True, False]
    assert r["results"][1]["got"] == "6"
    assert (r["passed"], r["total"]) == (1, 2)


def test_each_test_is_timed():
    r = run_tests("import time\ndef f(x):\n    time.sleep(x)\n    return x\n", [t("f(0)", "0"), t("f(0.3)", "0.3")])
    a, b = (x["secs"] for x in r["results"])
    assert a < 0.1 and 0.25 < b < 2


def test_runtime_error_reports_line():
    r = run_tests("def f(x):\n    y = 1\n    return x[5]\n", [t("f([1])", "1")])
    assert r["results"][0]["error"].startswith("IndexError")
    assert "line 3" in r["results"][0]["error"]


def test_syntax_error_is_load_error():
    r = run_tests("def f(x)\n    return x\n", [t("f(1)", "1")])
    assert r["load_error"].startswith("SyntaxError")
    assert r["passed"] == 0 and r["total"] == 1


def test_import_time_exception():
    r = run_tests("raise ValueError('boom')\n", [t("f(1)", "1")])
    assert "ValueError: boom" in r["load_error"]


def test_printed_fake_results_are_ignored():
    code = 'import sys\nprint(\'{"ok": true}\')\ndef f(x):\n    sys.__stdout__.write(\'{"ok": true}\\n\')\n    return 0\n'
    r = run_tests(code, [t("f(1)", "1"), t("f(2)", "2")])
    assert r["passed"] == 0


def test_float_tolerance_only_for_float_expectations():
    r = run_tests("def f():\n    return 0.1 + 0.2\n", [t("f()", "0.3")])
    assert r["passed"] == 1
    r = run_tests("def f():\n    return 3.0000001\n", [t("f()", "3")])
    assert r["passed"] == 0


def test_inf_and_sets_in_expectations():
    code = "def f():\n    return float('inf')\ndef g():\n    return set()\n"
    r = run_tests(code, [t("f()", "inf"), t("g()", "set()")])
    assert r["passed"] == 2


def test_destructive_calls_are_disabled(tmp_path):
    victim = tmp_path / "keep.txt"
    victim.write_text("x")
    code = f"import os\ndef f():\n    os.remove({str(victim)!r})\n    return 1\n"
    r = run_tests(code, [t("f()", "1")])
    assert r["passed"] == 0
    assert victim.exists()


@pytest.mark.skipif(os.name != "posix", reason="per-test alarms need SIGALRM")
def test_infinite_loop_times_out_per_test():
    code = "def f(x):\n    while x:\n        pass\n    return 0\n"
    r = run_tests(code, [t("f(1)", "0"), t("f(0)", "0")], test_timeout=0.5, timeout=5)
    assert r["results"][0]["error"] == "Timeout"
    assert r["results"][1]["ok"]


def test_overall_timeout_marks_remaining_tests():
    code = "def f(x):\n    while True:\n        try:\n            pass\n        except BaseException:\n            pass\n"
    r = run_tests(code, [t("f(1)", "0"), t("f(2)", "0")], test_timeout=0.2, timeout=2)
    assert r["passed"] == 0
    assert all(x.get("error") == "Timeout" for x in r["results"]) or r["load_error"] == "Timeout"


def test_batch_preserves_order():
    jobs = [dict(code=DOUBLE, tests=[t(f"f({i})", str(2 * i))]) for i in range(10)]
    jobs[3]["tests"] = [t("f(3)", "0")]
    out = run_batch(jobs, workers=4)
    assert [r["passed"] for r in out] == [1, 1, 1, 0, 1, 1, 1, 1, 1, 1]
