import json
import re

SYSTEM = """You are an expert Python developer. The repository contains one file, `solution.py`, which is meant to implement the task below, but it has a bug and some tests fail. Find and fix the bug.

You work in turns. Each reply contains a short piece of reasoning followed by exactly one action. After the action, stop: the environment runs it and replies with the result. Never write the result of an action yourself.

The actions are:

<run_tests/>
Runs the visible tests on the current solution.py and reports which ones fail.

<write>
```python
the complete new contents of solution.py
```
</write>
Replaces solution.py with the code you give.

<submit/>
Ends the episode. solution.py is then graded on a larger hidden test suite.

Example of one reply:
The loop skips the last element, so the sum is too small. I will fix the range.
<write>
```python
def total(xs):
    s = 0
    for i in range(len(xs)):
        s += xs[i]
    return s
```
</write>

You have at most {max_turns} actions. When you run out, the current solution.py is graded."""

SYSTEM_NOEXAMPLE = SYSTEM.replace(SYSTEM[SYSTEM.index("Example of one reply:"):SYSTEM.index("You have at most")], "")

SYSTEM_SINGLE = """You are an expert Python developer. The repository contains one file, `solution.py`, which is meant to implement the task below, but it has a bug and some tests fail. Find and fix the bug.

Reason briefly, then end your reply with the complete fixed file in this format:

<write>
```python
the complete new contents of solution.py
```
</write>

solution.py is then graded on a hidden test suite."""

USER = """Task:
{prompt}

Current solution.py:
```python
{code}
```"""

WRITE_RE = re.compile(r"<write>\s*(?:```(?:python|py)?[ \t]*\n(.*?)```|(.*?))\s*</write>", re.S | re.I)
TAG_RE = re.compile(r"<(run_tests|submit)\s*/?>", re.I)
BLOCK_RE = re.compile(r"```(?:python|py)[ \t]*\n(.*?)```", re.S)
STOP = ["</write>", "</WRITE>", "<run_tests/>", "<run_tests>", "<submit/>", "<submit>"]


def load_tasks(path, limit=None):
    with open(path, encoding="utf-8") as f:
        tasks = [json.loads(line) for line in f]
    return tasks[:limit] if limit else tasks


def parse_action(text):
    found = [(m.start(), "write", m.group(1) if m.group(1) is not None else m.group(2)) for m in WRITE_RE.finditer(text)]
    found += [(m.start(), m.group(1).lower(), None) for m in TAG_RE.finditer(text)]
    if not found:
        blocks = BLOCK_RE.findall(text)
        found = [(0, "write", blocks[-1])] if blocks else []
    if not found:
        return "invalid", None
    _, kind, code = min(found, key=lambda x: x[0])
    if kind == "write":
        code = code.strip("\n")
        return ("write", code + "\n") if code.strip() else ("invalid", None)
    return kind, None


def clip(s, n=200):
    return s if len(s) <= n else s[:n] + "..."


def format_tests(task, result, feedback="full"):
    if result["load_error"]:
        return f"solution.py failed to load: {result['load_error']}"
    n, ok = result["total"], result["passed"]
    head = f"Ran {n} visible tests: {ok} passed, {n - ok} failed."
    if feedback == "counts" or ok == n:
        return head
    lines = [head]
    for i, (t, r) in enumerate(zip(task["visible"], result["results"]), 1):
        if r["ok"]:
            lines.append(f"Test {i} passed")
            continue
        lines += [f"Test {i} FAILED", f"  call: {clip(t['call'])}", f"  expected: {clip(t['expected'])}"]
        lines.append(f"  error: {r['error']}" if r.get("error") else f"  got: {clip(r['got'])}")
    return "\n".join(lines)


class Episode:
    def __init__(self, task, max_turns=8, mode="multi", feedback="full", example=True):
        self.task, self.max_turns, self.mode, self.feedback, self.example = task, max_turns, mode, feedback, example
        self.code = task["buggy"]
        self.turns = []
        self.done = False
        self.submitted = False
        self.end_reason = None

    def messages(self):
        multi = SYSTEM if self.example else SYSTEM_NOEXAMPLE
        system = SYSTEM_SINGLE if self.mode == "single" else multi.format(max_turns=self.max_turns)
        return [{"role": "system", "content": system},
                {"role": "user", "content": USER.format(prompt=self.task["prompt"], code=self.code.rstrip("\n"))}]

    def act(self, text):
        kind, code = parse_action(text)
        if self.mode == "single" and kind != "write":
            kind = "invalid"
        turn = {"action": kind, "text": text}
        if kind == "write":
            turn["same"] = code == self.code
            self.code = code
            turn["code"] = code
        elif any(b.strip() != self.code.strip() for b in BLOCK_RE.findall(text)):
            turn["ignored_code"] = True
        self.turns.append(turn)
        left = self.max_turns - len(self.turns)
        if kind == "submit" or self.mode == "single":
            self.submitted = kind == "submit"
            self.finish("submit" if kind == "submit" else "single")
        elif left <= 0:
            self.finish("max_turns")
        return kind

    def observe(self, test_result=None):
        turn = self.turns[-1]
        left = self.max_turns - len(self.turns)
        tail = f"\n\n{left} action{'s' if left != 1 else ''} left."
        if turn["action"] == "run_tests":
            obs = format_tests(self.task, test_result, self.feedback)
        elif turn["action"] == "write" and turn["same"]:
            obs = "solution.py is unchanged: the new contents are identical to the current file."
        elif turn["action"] == "write":
            obs = f"solution.py updated ({len(self.code.splitlines())} lines)."
            try:
                compile(self.code, "solution.py", "exec")
            except SyntaxError as e:
                obs += f" Warning: it does not parse: SyntaxError: {e.msg} (line {e.lineno})."
        else:
            obs = "No valid action found. End your reply with exactly one of <run_tests/>, <write>...</write> or <submit/>."
        if turn.get("ignored_code"):
            obs = "Note: solution.py was not changed. A code block in your reasoning does not edit the file, only <write> does.\n\n" + obs
        turn["obs"] = obs + tail
        return turn["obs"]

    def finish(self, reason):
        self.done = True
        self.end_reason = self.end_reason or reason

    def test_job(self, hidden=False):
        t = self.task
        tests = t["hidden"] if hidden else t["visible"]
        return dict(code=self.code, tests=tests, atol=t["atol"], timeout=t["timeout"] if hidden else 10.0)
