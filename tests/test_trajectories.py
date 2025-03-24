from scripts import trajectories as tr
from scripts.analyze import EXAMPLE


def ep(turns, solved=False, final="def f(x):\n    return x\n", submitted=False):
    return {"turns": turns, "solved": solved, "final_code": final, "submitted": submitted}


def write(ok, code="def f(x):\n    return x\n"):
    return {"action": "write", "hidden_ok": ok, "code": code}


def test_open_fence_needs_an_unsolved_file_with_one_fence_at_the_top():
    assert tr.open_fence(ep([], final="```python\ndef f(x):\n    return x\n"))
    assert not tr.open_fence(ep([], final="```python\ndef f(x):\n    return x\n```\n"))
    assert not tr.open_fence(ep([], solved=True, final="```python\ndef f(x):\n"))


def test_overwrote_fix_needs_the_example_after_a_correct_write():
    example = EXAMPLE + "\n    return sum(xs)\n"
    assert tr.overwrote_fix(ep([write(True), write(False, example)], final=example))
    assert not tr.overwrote_fix(ep([write(False, example), write(True)], final=example))
    assert not tr.overwrote_fix(ep([write(True), write(False)]))


def test_failing_run_reads_the_observation_and_skips_a_run_without_one():
    passed = {"action": "run_tests", "obs": "Ran 3 visible tests: 3 passed, 0 failed.\n\n5 actions left."}
    failed = {"action": "run_tests", "obs": "Ran 3 visible tests: 1 passed, 2 failed.\n\n5 actions left."}
    assert tr.failing_run(ep([write(False), failed]))
    assert not tr.failing_run(ep([write(True), passed, {"action": "run_tests"}]))


def test_pattern_and_trim():
    e = ep([write(True), {"action": "invalid"}, {"action": "run_tests"}, {"action": "submit"}])
    assert tr.pattern(e) == "WITS"
    assert tr.trim("a\nb\nc", lines=2) == "a\nb\n[trimmed]"
    assert tr.trim("a\nb") == "a\nb"
