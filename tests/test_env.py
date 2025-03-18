import hashlib

from mswe.env import SYSTEM, Episode, format_tests, parse_action

TASK = {
    "id": "t/1", "source": "toy", "split": "test", "entry": "f", "prompt": "Return x doubled.",
    "buggy": "def f(x):\n    return x * 3\n", "reference": "def f(x):\n    return x * 2\n",
    "bug": {"family": "arith"}, "visible": [{"call": "f(1)", "expected": "2"}, {"call": "f(0)", "expected": "0"}],
    "hidden": [{"call": f"f({i})", "expected": str(2 * i)} for i in range(5)], "atol": 0.0, "timeout": 10.0
}

FIX = "Multiply by two.\n<write>\n```python\ndef f(x):\n    return x * 2\n```\n</write>"


def test_parse_write_fenced_and_bare():
    assert parse_action(FIX) == ("write", "def f(x):\n    return x * 2\n")
    assert parse_action("<write>\ndef f(x):\n    return 1\n</write>") == ("write", "def f(x):\n    return 1\n")


def test_parse_tags_and_first_action_wins():
    assert parse_action("Let me check. <run_tests/>") == ("run_tests", None)
    assert parse_action("<run_tests>") == ("run_tests", None)
    assert parse_action("<RUN_TESTS/>") == ("run_tests", None)
    assert parse_action("First <run_tests/> then\n<submit/>") == ("run_tests", None)
    assert parse_action(FIX + "\n<submit/>")[0] == "write"


def test_bare_code_block_counts_as_write():
    text = "Fixed:\n```python\ndef f(x):\n    return 1\n```\nand\n```python\ndef f(x):\n    return 2 * x\n```"
    assert parse_action(text) == ("write", "def f(x):\n    return 2 * x\n")


def test_parse_invalid():
    assert parse_action("Run_tests/ please") == ("invalid", None)
    assert parse_action("<write>\n```python\n```\n</write>") == ("invalid", None)
    assert parse_action("") == ("invalid", None)


def test_format_tests_full_and_counts():
    res = {"load_error": None, "passed": 1, "total": 2,
           "results": [{"ok": True}, {"ok": False, "got": "3"}]}
    full = format_tests(TASK, res)
    assert "1 passed, 1 failed" in full and "Test 2 FAILED" in full and "got: 3" in full
    assert "f(0)" in full and "expected: 0" in full
    assert format_tests(TASK, res, "counts") == "Ran 2 visible tests: 1 passed, 1 failed."
    assert "failed to load" in format_tests(TASK, {"load_error": "SyntaxError: x", "passed": 0, "total": 2, "results": []})


def test_episode_write_then_submit():
    e = Episode(TASK, max_turns=4)
    assert e.act(FIX) == "write" and not e.done
    assert "updated (2 lines)" in e.observe() and "3 actions left" in e.turns[-1]["obs"]
    assert e.act("<submit/>") == "submit"
    assert e.done and e.submitted and e.end_reason == "submit"
    assert e.code == TASK["reference"]


def test_episode_runs_out_of_turns():
    e = Episode(TASK, max_turns=2)
    e.act("hmm")
    assert "No valid action" in e.observe()
    e.act("<run_tests/>")
    assert e.done and not e.submitted and e.end_reason == "max_turns"
    assert e.code == TASK["buggy"]


def test_code_outside_write_is_flagged():
    e = Episode(TASK, max_turns=4)
    e.act("Fixed:\n```python\ndef f(x):\n    return x * 2\n```\n<run_tests/>")
    obs = e.observe({"load_error": None, "passed": 0, "total": 2, "results": [{"ok": False, "got": "3"}] * 2})
    assert obs.startswith("Note: solution.py was not changed") and "Ran 2 visible tests" in obs
    assert e.code == TASK["buggy"]
    e.act("```python\n" + TASK["buggy"] + "```\n<run_tests/>")
    assert "ignored_code" not in e.turns[-1]


def test_identical_write_is_reported():
    e = Episode(TASK, max_turns=4)
    e.act("<write>\n" + TASK["buggy"] + "</write>")
    assert e.observe().startswith("solution.py is unchanged")


def test_syntax_warning_after_write():
    e = Episode(TASK, max_turns=3)
    e.act("<write>\ndef f(x)\n    return 1\n</write>")
    assert "does not parse" in e.observe()


def test_single_mode_ends_after_one_reply():
    e = Episode(TASK, mode="single")
    assert "<run_tests/>" not in e.messages()[0]["content"]
    e.act("<run_tests/>")
    assert e.done and e.turns[-1]["action"] == "invalid"
    e = Episode(TASK, mode="single")
    e.act(FIX)
    assert e.done and e.code == TASK["reference"]


def test_default_prompt_is_unchanged_and_keeps_the_example():
    assert hashlib.sha256(SYSTEM.encode()).hexdigest()[:16] == "94411530366c1469"
    full = Episode(TASK).messages()[0]["content"]
    assert full == SYSTEM.format(max_turns=8) and "def total(xs):" in full


def test_example_option_removes_only_the_example_block():
    full = Episode(TASK).messages()[0]["content"]
    bare = Episode(TASK, example=False).messages()[0]["content"]
    start, end = full.index("Example of one reply:"), full.index("You have at most")
    assert bare == full[:start] + full[end:]
    assert "Example" not in bare and "total" not in bare and "\n\n\n" not in bare
    assert all(s in bare for s in ("<run_tests/>", "<write>", "<submit/>", "You have at most 8 actions"))
    assert Episode(TASK, example=False).messages()[1] == Episode(TASK).messages()[1]
    assert Episode(TASK, mode="single", example=False).messages() == Episode(TASK, mode="single").messages()


def test_jobs_use_the_right_suites():
    e = Episode(TASK)
    assert e.test_job()["tests"] == TASK["visible"]
    assert e.test_job(hidden=True)["tests"] == TASK["hidden"]
