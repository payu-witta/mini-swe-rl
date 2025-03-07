import json
import os
import secrets
import signal
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

RUNNER = r'''
import builtins, contextlib, io, json, math, signal, sys, time, traceback

payload = json.loads(sys.stdin.read())
nonce = payload["nonce"]
out = sys.__stdout__
consts = {"inf": math.inf, "nan": math.nan}


class TestTimeout(BaseException):
    pass


def emit(obj):
    out.write(nonce + json.dumps(obj) + "\n")
    out.flush()


def where(tb):
    line = None
    for frame, lineno in traceback.walk_tb(tb):
        if frame.f_code.co_filename == "solution.py":
            line = lineno
    return f" (solution.py line {line})" if line else ""


def describe(e):
    msg = str(e).strip().splitlines()
    msg = msg[0][:200] if msg else ""
    return f"{type(e).__name__}: {msg}" if msg else type(e).__name__


def floats(x):
    if isinstance(x, float):
        return True
    return isinstance(x, (list, tuple)) and all(isinstance(i, float) for i in x)


def close(a, b, atol):
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(close(x, y, atol) for x, y in zip(a, b))
    try:
        return math.isclose(a, b, rel_tol=1e-7, abs_tol=atol) or (math.isnan(a) and math.isnan(b))
    except TypeError:
        return False


def same(got, exp, atol):
    try:
        if bool(got == exp):
            return True
    except Exception:
        return False
    if atol == 0 and floats(exp):
        atol = 1e-6
    return atol != 0 and close(got, exp, atol)


def guard():
    import os, shutil, subprocess
    for name in ["kill", "system", "putenv", "remove", "removedirs", "rmdir", "fchdir", "setuid", "fork", "forkpty",
                 "killpg", "rename", "renames", "truncate", "replace", "unlink", "fchmod", "fchown", "chmod", "chown",
                 "chroot", "lchown", "chdir", "execv", "execve", "execvp", "execvpe", "spawnv", "spawnve", "popen"]:
        if hasattr(os, name):
            setattr(os, name, None)
    shutil.rmtree = shutil.move = shutil.chown = None
    subprocess.Popen = None
    builtins.help = None


def on_alarm(signum, frame):
    raise TestTimeout()


alarm = hasattr(signal, "setitimer")
if alarm:
    signal.signal(signal.SIGALRM, on_alarm)

guard()
sink = io.StringIO()
ns = {"__name__": "solution"}
try:
    with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
        exec(compile(payload["code"], "solution.py", "exec"), ns)
except SyntaxError as e:
    emit({"load_error": f"SyntaxError: {e.msg} (solution.py line {e.lineno})"})
    sys.exit(0)
except BaseException as e:
    emit({"load_error": describe(e) + where(e.__traceback__)})
    sys.exit(0)

emit({"load_error": None})
for t in payload["tests"]:
    sink.seek(0)
    sink.truncate()
    try:
        exp = eval(t["expected"], {}, consts)
        if alarm:
            signal.setitimer(signal.ITIMER_REAL, payload["test_timeout"])
        t0 = time.perf_counter()
        with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
            got = eval(t["call"], ns, consts)
        secs = round(time.perf_counter() - t0, 4)
        if alarm:
            signal.setitimer(signal.ITIMER_REAL, 0)
        if same(got, exp, payload["atol"]):
            emit({"ok": True, "secs": secs})
        else:
            emit({"ok": False, "got": repr(got)[:300], "secs": secs})
    except TestTimeout:
        emit({"ok": False, "error": "Timeout"})
    except BaseException as e:
        if alarm:
            signal.setitimer(signal.ITIMER_REAL, 0)
        emit({"ok": False, "error": describe(e) + where(e.__traceback__)})
'''


def _limits(mem_mb):
    def f():
        import resource
        mem = mem_mb * 1024 * 1024
        resource.setrlimit(resource.RLIMIT_AS, (mem, mem))
        resource.setrlimit(resource.RLIMIT_FSIZE, (1 << 20, 1 << 20))
    return f


def run_tests(code, tests, atol=0.0, timeout=10.0, test_timeout=2.0, mem_mb=2048):
    nonce = secrets.token_hex(8)
    payload = json.dumps({"nonce": nonce, "code": code, "tests": tests, "atol": atol, "test_timeout": test_timeout})
    env = {"PATH": os.environ.get("PATH", ""), "PYTHONHASHSEED": "0", "OMP_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    if os.name == "nt":
        env["SYSTEMROOT"] = os.environ.get("SYSTEMROOT", "")
    posix = os.name == "posix"
    t0 = time.time()
    with tempfile.TemporaryDirectory() as cwd:
        p = subprocess.Popen([sys.executable, "-s", "-P", "-c", RUNNER], cwd=cwd, env=env, stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8",
                             errors="replace", start_new_session=posix, preexec_fn=_limits(mem_mb) if posix else None)
        timed_out = False
        try:
            stdout, _ = p.communicate(payload, timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            if posix:
                os.killpg(p.pid, signal.SIGKILL)
            else:
                p.kill()
            stdout, _ = p.communicate()
    secs = round(time.time() - t0, 3)
    lines = [json.loads(s[len(nonce):]) for s in stdout.splitlines() if s.startswith(nonce)]
    if not lines or lines[0]["load_error"]:
        err = lines[0]["load_error"] if lines else "Timeout" if timed_out else "the process exited before loading solution.py"
        return {"load_error": err, "results": [], "passed": 0, "total": len(tests), "secs": secs}
    results = lines[1:len(tests) + 1]
    missing = len(tests) - len(results)
    if missing:
        err = "Timeout" if timed_out else "the process exited during this test"
        results += [{"ok": False, "error": err}] * missing
    return {"load_error": None, "results": results, "passed": sum(r["ok"] for r in results), "total": len(tests), "secs": secs}


def run_batch(jobs, workers=None):
    with ThreadPoolExecutor(max_workers=workers or os.cpu_count()) as ex:
        return list(ex.map(lambda j: run_tests(**j), jobs))
