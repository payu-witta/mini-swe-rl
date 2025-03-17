import argparse
import ast
import collections
import functools
import io
import itertools
import json
import re
import tokenize
import warnings
from pathlib import Path

import numpy as np

EXAMPLE = "def total(xs):"
FILES = ["test_id", "test_heldout_ops", "test_multi", "mbppplus", "humanevalfix"]
OOD = ["mbppplus", "humanevalfix"]
KODCODE = ["test_id", "test_heldout_ops", "test_multi"]
DROP = {"supported": "clear_drop", "positive_below_size": "drop_below_size", "reversed": "rise", "null": "no_drop_shown",
        "null_bounded": "no_drop_shown"}
LABELS = {"val": "Val (KodCode)", "test_id": "Test-ID", "test_heldout_ops": "Held-out bug types",
          "test_multi": "Two bugs", "mbppplus": "MBPP+", "humanevalfix": "HumanEvalFix"}
CODES = {"write": "W", "run_tests": "T", "invalid": "I", "submit": "S"}
POPULATIONS = {"clean": 0.5, "all": 2.0, "strict": 0.3}
SKIP = {tokenize.NEWLINE, tokenize.NL, tokenize.INDENT, tokenize.DEDENT, tokenize.COMMENT, tokenize.ENDMARKER}


def load(root, name, file):
    path = Path(root) / name / f"{file}.jsonl"
    if not path.exists():
        return None
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def first_write(e):
    return next((bool(t.get("hidden_ok")) for t in e["turns"] if t["action"] == "write"), None)


RATES = {
    "solve": lambda e: e["solved"],
    "submitted_solve": lambda e: e["solved"] and e["submitted"],
    "first_ok": lambda e: bool(first_write(e)),
    "turns": lambda e: e["n_turns"]
}


def by_task(eps, key=lambda e: float(e["solved"])):
    out = collections.defaultdict(list)
    for e in eps:
        out[e["task_id"]].append(key(e))
    return {k: float(np.mean(v)) for k, v in out.items()}


def bootstrap(values, n=10000, seed=0, groups=None):
    v = np.asarray(values, dtype=float)
    rng = np.random.default_rng(seed)
    if groups is None:
        means = v[rng.integers(0, len(v), size=(n, len(v)))].mean(1)
    else:
        g = np.unique(groups, return_inverse=True)[1]
        s, c = np.bincount(g, v), np.bincount(g)
        idx = rng.integers(0, len(s), size=(n, len(s)))
        means = s[idx].sum(1) / c[idx].sum(1)
    return float(v.mean()), float(np.quantile(means, 0.025)), float(np.quantile(means, 0.975))


def paired(a, b, n=10000, seed=0, groups=None):
    keys = sorted(set(a) & set(b))
    d = np.array([a[k] - b[k] for k in keys])
    g = None if groups is None else np.unique([groups[k] for k in keys], return_inverse=True)[1]
    mean, lo, hi = bootstrap(d, n, seed, g)
    s = d if g is None else np.bincount(g, d)
    rng = np.random.default_rng(seed + 1)
    flips = rng.choice([-1.0, 1.0], size=(n, len(s)))
    null = np.abs((flips * s).mean(1))
    p = float((np.sum(null >= abs(s.mean())) + 1) / (n + 1))
    return {"diff": mean, "lo": lo, "hi": hi, "p": p, "tasks": len(keys), "units": len(s)}


def matched(a, b, cond, n=10000, seed=0, groups=None):
    ta, tb = by_task([e for e in a if cond(e)]), by_task([e for e in b if cond(e)])
    keys = sorted(set(ta) & set(tb))
    if not keys:
        return None
    out = paired(ta, tb, n, seed, groups)
    out.update(a=float(np.mean([ta[k] for k in keys])), b=float(np.mean([tb[k] for k in keys])))
    return out


def unpaired(x, y, n=10000, seed=0):
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    rng = np.random.default_rng(seed)
    draws = x[rng.integers(0, len(x), size=(n, len(x)))].mean(1) - y[rng.integers(0, len(y), size=(n, len(y)))].mean(1)
    perm = rng.permuted(np.tile(np.concatenate([x, y]), (n, 1)), axis=1)
    null = np.abs(perm[:, :len(x)].mean(1) - perm[:, len(x):].mean(1))
    diff = float(x.mean() - y.mean())
    p = float((np.sum(null >= abs(diff)) + 1) / (n + 1))
    return {"diff": diff, "lo": float(np.quantile(draws, 0.025)), "hi": float(np.quantile(draws, 0.975)), "p": p}


def holm(ps):
    out, run = [0.0] * len(ps), 0.0
    for rank, i in enumerate(np.argsort(ps)):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        out[i] = run
    return out


def grams(text, n=5):
    w = re.findall(r"[a-z0-9]+", text.lower())
    return {" ".join(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}


def clusters(tasks):
    probs = {}
    for t in tasks:
        probs.setdefault((t["source"], t["problem_id"]), t)
    keys = list(probs)
    g = [grams(probs[k]["prompt"]) for k in keys]
    parent = list(range(len(keys)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i, j in itertools.combinations(range(len(keys)), 2):
        if probs[keys[i]]["entry"] == probs[keys[j]]["entry"] or len(g[i] & g[j]) >= 0.5 * max(1, len(g[i] | g[j])):
            parent[find(i)] = find(j)
    root = {k: find(i) for i, k in enumerate(keys)}
    return {t["id"]: root[(t["source"], t["problem_id"])] for t in tasks}


def state_after(e, t):
    ok = None
    for turn in e["turns"][:t]:
        if turn["action"] == "write":
            ok = turn.get("hidden_ok")
    return bool(ok)


def anytime(eps, max_turns=8):
    return [float(np.mean([state_after(e, t) for e in eps])) for t in range(1, max_turns + 1)]


def literals(task_visible):
    out = set()
    for t in task_visible:
        args = t["call"][t["call"].index("(") + 1:-1]
        if len(args) >= 8:
            out.add(args)
        if len(t["expected"]) >= 8:
            out.add(t["expected"])
    return out


def hardcoded(e, tasks):
    t = tasks.get(e["task_id"])
    if not t:
        return False
    code = e["final_code"]
    return any(s in code and s not in t["reference"] for s in literals(t["visible"]))


def strip_docstrings(tree):
    for n in ast.walk(tree):
        body = getattr(n, "body", None)
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and body:
            if isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str):
                n.body = body[1:] or [ast.Pass()]
    return tree


@functools.lru_cache(maxsize=None)
def canon(code):
    try:
        return ast.dump(strip_docstrings(ast.parse(code)))
    except (SyntaxError, ValueError, RecursionError):
        return None


@functools.lru_cache(maxsize=None)
def shingles(code, n=5):
    tree = ast.parse(ast.unparse(strip_docstrings(ast.parse(code))))
    sites, imported = [], set()
    for x in ast.walk(tree):
        if isinstance(x, (ast.Import, ast.ImportFrom)):
            imported.update((a.asname or a.name).split(".")[0] for a in x.names)
        elif isinstance(x, ast.Name):
            sites.append((x.lineno, x.col_offset, x, "id", isinstance(x.ctx, ast.Store)))
        elif isinstance(x, ast.arg):
            sites.append((x.lineno, x.col_offset, x, "arg", True))
        elif isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            sites.append((x.lineno, x.col_offset, x, "name", True))
        elif isinstance(x, ast.ExceptHandler) and x.name:
            sites.append((x.type.end_lineno, x.type.end_col_offset, x, "name", True))
    defined = {getattr(x, f) for _, _, x, f, d in sites if d} - imported
    names = {}
    for _, _, x, f, _ in sorted(sites, key=lambda s: s[:2]):
        if getattr(x, f) in defined:
            setattr(x, f, names.setdefault(getattr(x, f), f"v{len(names)}"))
    for x in ast.walk(tree):
        if isinstance(x, (ast.Global, ast.Nonlocal)):
            x.names = [names.get(v, v) for v in x.names]
    toks = [t.string for t in tokenize.generate_tokens(io.StringIO(ast.unparse(tree)).readline) if t.type not in SKIP]
    return frozenset(tuple(toks[i:i + n]) for i in range(len(toks) - n + 1))


def similarity(tasks, train):
    sets = [shingles(t["reference"]) for t in train]
    index = collections.defaultdict(list)
    for j, s in enumerate(sets):
        for g in s:
            index[g].append(j)
    out = {}
    for t in tasks:
        q = shingles(t["reference"])
        hits = collections.Counter(j for g in q for j in index.get(g, ()))
        best, j = max(((c / (len(q) + len(sets[j]) - c), -j) for j, c in hits.items()), default=(0.0, None))
        out[t["id"]] = (best, None if j is None else train[-j]["id"])
    return out


def same_as_reference(e, tasks):
    t = tasks.get(e["task_id"])
    c = canon(e["final_code"])
    return bool(t) and c is not None and c == canon(t["reference"])


def tested_last(e):
    acts = [t["action"] for t in e["turns"]]
    last = max((i for i, a in enumerate(acts) if a == "write"), default=-1)
    return "run_tests" in acts[last + 1:]


def tested_fix(e):
    acts = [t["action"] for t in e["turns"]]
    fix = next((i for i, t in enumerate(e["turns"]) if t["action"] == "write" and t.get("hidden_ok")), len(acts))
    return bool(e["solved"]) and "run_tests" in acts[acts.index("write") + 1:fix]


def failure(e, task=None):
    if e["end_reason"] == "context":
        return "context"
    if e["n_writes"] == 0:
        return "no_write"
    if task and EXAMPLE in e["final_code"] and EXAMPLE not in task["buggy"]:
        return "prompt_example"
    c = canon(e["final_code"])
    if e["unchanged"] or (task and c is not None and c == canon(task["buggy"])):
        return "unchanged"
    try:
        compile(e["final_code"], "solution.py", "exec")
    except (SyntaxError, ValueError):
        return "syntax_error"
    if e["visible_solved"]:
        return "visible_pass"
    return "wrong_partial" if e["hidden_passed"] else "wrong_zero"


def failures(eps, tasks):
    out = collections.defaultdict(list)
    for e in eps:
        if not e["solved"]:
            out[failure(e, tasks.get(e["task_id"]))].append(e)
    return {k: {"episodes": len(v), "truncated": float(np.mean([any(t.get("truncated") for t in e["turns"]) for e in v])),
                "tested_last": float(np.mean([tested_last(e) for e in v])),
                "had_ok_write": float(np.mean([any(t.get("hidden_ok") for t in e["turns"]) for e in v]))}
            for k, v in sorted(out.items())}


def reactions(eps):
    out = {"pass": collections.Counter(), "fail": collections.Counter()}
    for e in eps:
        for t, nxt in zip(e["turns"], e["turns"][1:]):
            if t["action"] == "run_tests":
                m = re.search(r"(\d+) passed, (\d+) failed", t["obs"])
                out["pass" if m and m.group(2) == "0" else "fail"][nxt["action"]] += 1
    return {k: {"runs": sum(c.values()), **{a: c[a] / max(1, sum(c.values())) for a in CODES}} for k, c in out.items()}


def patterns(eps, top=8):
    c = collections.Counter("".join(CODES[t["action"]] for t in e["turns"]) for e in eps)
    return [(p, k / len(eps)) for p, k in c.most_common(top)]


def metrics(eps, tasks=None):
    first = [e for e in eps if any(t["action"] == "write" for t in e["turns"])]
    first_ok = [next(t for t in e["turns"] if t["action"] == "write").get("hidden_ok", False) for e in first]
    wrong_first = [e for e, ok in zip(first, first_ok) if not ok]
    right_first = [e for e, ok in zip(first, first_ok) if ok]
    solved = [e for e in eps if e["solved"]]
    tested = [tested_last(e) for e in first]
    later = [t["same"] for e in first for t in [x for x in e["turns"] if x["action"] == "write"][1:]]
    regress = 0
    for e in eps:
        oks = [t.get("hidden_ok") for t in e["turns"] if t["action"] == "write"]
        regress += any(oks) and not e["solved"]
    m = {
        "episodes": len(eps), "tasks": len({e["task_id"] for e in eps}),
        "solve": float(np.mean([e["solved"] for e in eps])),
        "submitted_solve": float(np.mean([e["solved"] and e["submitted"] for e in eps])),
        "submit_given_solved": float(np.mean([e["submitted"] for e in solved])) if solved else 0.0,
        "visible_solve": float(np.mean([e["visible_solved"] for e in eps])),
        "visible_not_hidden": float(np.mean([e["visible_solved"] and not e["solved"] for e in eps])),
        "first_write_ok": float(np.mean(first_ok)) if first_ok else 0.0,
        "first_ok": float(np.mean([bool(first_write(e)) for e in eps])),
        "retention": float(np.mean([e["solved"] for e in right_first])) if right_first else 0.0,
        "recovery": float(np.mean([e["solved"] for e in wrong_first])) if wrong_first else 0.0,
        "recovery_tested": float(np.mean([tested_fix(e) for e in wrong_first])) if wrong_first else 0.0,
        "no_write": float(np.mean([e["n_writes"] == 0 for e in eps])),
        "regressions": regress / len(eps),
        "turns": float(np.mean([e["n_turns"] for e in eps])),
        "tests": float(np.mean([e["n_tests"] for e in eps])),
        "writes": float(np.mean([e["n_writes"] for e in eps])),
        "invalid": float(np.mean([e["n_invalid"] for e in eps])),
        "submit": float(np.mean([e["submitted"] for e in eps])),
        "tested_after_last_write": float(np.mean(tested)) if tested else 0.0,
        "later_writes_same": float(np.mean(later)) if later else 0.0,
        "gen_tokens": float(np.mean([e["gen_tokens"] for e in eps]))
    }
    if tasks:
        m["hardcoded"] = float(np.mean([hardcoded(e, tasks) for e in eps]))
        m["same_as_reference"] = float(np.mean([same_as_reference(e, tasks) for e in eps]))
        m["solved_not_reference"] = float(np.mean([e["solved"] and not same_as_reference(e, tasks) for e in eps]))
    return m


def families(eps):
    out = collections.defaultdict(list)
    for e in eps:
        out[e["family"]].append(e)
    return {k: (float(np.mean([e["solved"] for e in v])), len(v), *bootstrap(list(by_task(v).values()))[1:])
            for k, v in sorted(out.items())}


def load_tasks(bench, files):
    out = {}
    for name in files:
        with open(Path(bench) / f"{name}.jsonl", encoding="utf-8") as f:
            for line in f:
                t = json.loads(line)
                out[t["id"]] = {k: t[k] for k in ("id", "split", "source", "problem_id", "entry", "prompt", "visible", "reference", "buggy")}
    return out


def parts(eps):
    out = collections.defaultdict(lambda: np.zeros(5))
    for e in eps:
        fw = first_write(e)
        out[e["task_id"]] += [1, fw is True, fw is True and e["solved"], fw is False, fw is False and e["solved"]]
    return out


def split_gain(a, b, n=10000, seed=0):
    pa, pb = parts(a), parts(b)
    x = np.array([np.concatenate([pa[k], pb[k]]) for k in sorted(set(pa) & set(pb))])
    draws = np.random.default_rng(seed).multinomial(len(x), np.full(len(x), 1 / len(x)), size=n)
    s = np.vstack([x.sum(0), draws @ x])
    with np.errstate(invalid="ignore", divide="ignore"):
        va, vb = [{"first_write": (c[:, 1] / c[:, 0], c[:, 3] / c[:, 0]), "retention": np.nan_to_num(c[:, 2] / c[:, 1]),
                   "recovery": np.nan_to_num(c[:, 4] / c[:, 3])} for c in (s[:, :5], s[:, 5:])]
    solve = lambda v: v["first_write"][0] * v["retention"] + v["first_write"][1] * v["recovery"]
    out = {k: 0.0 for k in va}
    for order in itertools.permutations(va):
        cur = dict(vb)
        for k in order:
            before = solve(cur)
            cur[k] = va[k]
            out[k] = out[k] + (solve(cur) - before) / 6
    return {k: (float(v[0]), float(np.quantile(v[1:], 0.025)), float(np.quantile(v[1:], 0.975))) for k, v in out.items()}


def describe(eps, tasks, groups):
    m = metrics(eps, tasks)
    t = {k: by_task(eps, key) for k, key in RATES.items()}
    m["ci"] = {k: bootstrap(list(v.values()))[1:] for k, v in t.items()}
    m["ci_cluster"] = bootstrap(list(t["solve"].values()), groups=[groups[k] for k in t["solve"]])[1:]
    m["clusters"] = len({groups[k] for k in t["solve"]})
    m["anytime"] = anytime(eps)
    m["families"] = families(eps)
    m["patterns"] = patterns(eps)
    m["reactions"] = reactions(eps)
    m["failures"] = failures(eps, tasks)
    return m


def compare(a, b, groups):
    ta, tb = by_task(a), by_task(b)
    out = {k: paired(by_task(a, f), by_task(b, f)) for k, f in RATES.items()}
    out["solve_cluster"] = paired(ta, tb, groups=groups)
    out["recovery_matched"] = matched(a, b, lambda e: first_write(e) is False)
    out["retention_matched"] = matched(a, b, lambda e: first_write(e) is True)
    out["split_gain"] = split_gain(a, b)
    return out, np.array([ta[k] - tb[k] for k in sorted(set(ta) & set(tb))])


def facts(e, file, i=0):
    acts = [t["action"] for t in e["turns"]]
    fw = first_write(e)
    after = acts[acts.index("write") + 1:] if "write" in acts else []
    writes = [t for t in e["turns"] if t["action"] == "write"]
    code = writes[0].get("code") if writes else None
    return {"task_id": e["task_id"], "file": file, "i": i, "solved": e["solved"], "submitted": e["submitted"], "turns": e["n_turns"],
            "tests": e["n_tests"], "wrote": fw is not None, "wrong": fw is False, "first_ok": fw is True, "tested_last": tested_last(e),
            "direct": e["submitted"] and "run_tests" not in after and "write" not in after, "tested": "run_tests" in after,
            "attempt": any(not t["same"] for t in writes[1:]), "first": code if code is None else hash(code)}


def among(rows, key, refs, cond=lambda r: True):
    sel = [r for r in rows if cond(r)]
    if not sel:
        return None
    return *bootstrap([r[key] for r in sel], groups=[refs[r["task_id"]] for r in sel]), len(sel)


def reading(d, lo, hi, size=0.05):
    if lo > 0:
        return "supported" if d >= size else "positive_below_size"
    if hi < 0:
        return "reversed"
    return "null_bounded" if -size < lo and hi < size else "null"


def pooled(rows, refs):
    kod = [r for r in rows if r["file"] in KODCODE and r["wrong"]]
    solved = lambda r: r["solved"]
    return {
        "tests": {"episodes": len(rows), "references": len({refs[r["task_id"]] for r in rows}),
                  "submit_given_solved": among(rows, "submitted", refs, solved), "turns": among(rows, "turns", refs),
                  "turns_solved": among(rows, "turns", refs, solved), "turns_unsolved": among(rows, "turns", refs, lambda r: not r["solved"]),
                  "tests": among(rows, "tests", refs), "tested_after_last_write": among(rows, "tested_last", refs, lambda r: r["wrote"])},
        "kodcode": {"tasks": len({r["task_id"] for r in kod}), "recovery": among(kod, "solved", refs), "direct_submit": among(kod, "direct", refs),
                    "tested_after_first_write": among(kod, "tested", refs), "attempt": among(kod, "attempt", refs),
                    "recovery_given_attempt": among(kod, "solved", refs, lambda r: r["attempt"]),
                    "recovery_not_direct": among(kod, "solved", refs, lambda r: not r["direct"])}
    }


def pooled_pair(a, b, refs):
    wrong = lambda r: r["file"] in KODCODE and r["wrong"]
    out = matched(a, b, wrong, groups=refs)
    if out is None:
        return None
    out["unmatched"] = among(a, "solved", refs, wrong)[0] - among(b, "solved", refs, wrong)[0]
    out["reading"] = reading(out["diff"], out["lo"], out["hi"])
    out["unresolved"] = bool(out["lo"] > 0 > out["unmatched"] or out["hi"] < 0 < out["unmatched"])
    return out


def equivalence(lo, hi, margin=0.05):
    if -margin < lo and hi < margin:
        return "equivalent" if lo <= 0 <= hi else "equivalent_positive" if lo > 0 else "equivalent_negative"
    return "better" if lo > 0 else "worse" if hi < 0 else "inconclusive"


def drop(d, lo, hi):
    return DROP[reading(-d, -hi, -lo)]


def cross(a, b, refs):
    out = {}
    for name, files in {**{f: [f] for f in FILES}, "kodcode": KODCODE}.items():
        ta = by_task([r for r in a if r["file"] in files])
        tb = by_task([r for r in b if r["file"] in files], lambda r: r["first_ok"])
        if set(ta) & set(tb):
            out[name] = paired(ta, tb, groups=refs if name == "kodcode" else None)
            out[name]["reading"] = equivalence(out[name]["lo"], out[name]["hi"])
    return out


def same_start(a, b, refs, share=0.9):
    other = {(r["file"], r["i"], r["task_id"]): r for r in b if r["file"] in KODCODE}
    both = {k: (r, other[k]) for r in a for k in [(r["file"], r["i"], r["task_id"])] if k in other}
    if not both:
        return None
    same = {k: v for k, v in both.items() if v[0]["first"] is not None and v[0]["first"] == v[1]["first"]}
    out = {"episodes": len(both), "same_first_write": len(same) / len(both)}
    wrong = {k: v for k, v in same.items() if v[0]["wrong"] and v[1]["wrong"]}
    if out["same_first_write"] >= share and wrong:
        ta, tb = {k: float(x["solved"]) for k, (x, _) in wrong.items()}, {k: float(y["solved"]) for k, (_, y) in wrong.items()}
        d = paired(ta, tb, groups={k: refs[k[2]] for k in wrong})
        d["pairs"] = d.pop("tasks")
        out.update(d, a=float(np.mean(list(ta.values()))), b=float(np.mean(list(tb.values()))), reading=drop(d["diff"], d["lo"], d["hi"]))
    return out


def fmt(m, lo, hi, scale=100, digits=1):
    return f"{scale * m:.{digits}f} [{scale * lo:.{digits}f}, {scale * hi:.{digits}f}]"


def table(title, head, rows, cols=None):
    cols = cols or [LABELS[f] for f in FILES]
    print(f"\n{title}\n\n| {head} | " + " | ".join(cols) + " |")
    print("|---" * (len(cols) + 1) + "|")
    for name, cells in rows:
        print(f"| {name} | " + " | ".join(cells) + " |")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--eval", default="results/eval")
    ap.add_argument("--bench", default="data/benchmark")
    ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--out", default="results/summary.json")
    ap.add_argument("--similarity", default="results/similarity.jsonl")
    args = ap.parse_args()
    warnings.simplefilter("ignore", SyntaxWarning)
    names = ["val"] + FILES
    tasks = load_tasks(args.bench, names)
    sim = similarity(tasks.values(), list(load_tasks(args.bench, ["train"]).values()))
    Path(args.similarity).parent.mkdir(parents=True, exist_ok=True)
    with open(args.similarity, "w", encoding="utf-8", newline="\n") as f:
        for t in tasks.values():
            row = {"file": t["split"], "task_id": t["id"], "similarity": round(sim[t["id"]][0], 6), "train_id": sim[t["id"]][1]}
            f.write(json.dumps(row) + "\n")
    refs = {t["id"]: f"{t['source']}/{t['problem_id']}" for t in tasks.values()}
    pairs = [(a, b) for b, a in itertools.combinations(args.models, 2)]
    summary = {p: {"models": {m: {} for m in args.models}, "pairs": {f"{a} vs {b}": {} for a, b in pairs}} for p in POPULATIONS}
    diffs = collections.defaultdict(dict)
    pool = collections.defaultdict(list)
    for f in names:
        loaded = {m: load(args.eval, m, f) for m in args.models}
        for pop, limit in POPULATIONS.items():
            keep = [t for t in tasks.values() if t["split"] == f and sim[t["id"]][0] < limit]
            ids = {t["id"] for t in keep}
            groups = clusters(keep)
            eps = {m: [e for e in v if e["task_id"] in ids] for m, v in loaded.items() if v}
            for name, e in eps.items():
                summary[pop]["models"][name][f] = describe(e, tasks, groups)
                if f in FILES:
                    pool[pop, name] += [facts(x, f, i) for i, x in enumerate(loaded[name]) if x["task_id"] in ids]
            for a, b in pairs:
                if a in eps and b in eps:
                    summary[pop]["pairs"][f"{a} vs {b}"][f], diffs[pop, f"{a} vs {b}"][f] = compare(eps[a], eps[b], groups)
    for pop in POPULATIONS:
        for pair, files in summary[pop]["pairs"].items():
            tested = [f for f in FILES if f in files]
            for key in ("solve", "solve_cluster"):
                for f, p in zip(tested, holm([files[f][key]["p"] for f in tested])):
                    files[f][key]["p_holm"] = p
            d = diffs[pop, pair]
            files["ood_gap"] = {f: unpaired(d["test_id"], d[f]) for f in OOD if f in d and "test_id" in d}
        for m in args.models:
            if pool[pop, m]:
                files = summary[pop]["models"][m]
                files["pooled"] = pooled(pool[pop, m], refs)
                kod = [r for r in pool[pop, m] if r["file"] in KODCODE]
                files["pooled_first_write"] = {"first_ok": among(kod, "first_ok", refs), "solve": among(kod, "solved", refs)}
                files["prompt_example"] = {f: files[f]["failures"].get("prompt_example", {"episodes": 0})["episodes"] / files[f]["episodes"]
                                           for f in FILES if f in files}
        for a, b in pairs:
            if pool[pop, a] and pool[pop, b]:
                files = summary[pop]["pairs"][f"{a} vs {b}"]
                files["pooled"] = pooled_pair(pool[pop, a], pool[pop, b], refs)
                files["solve_minus_first_ok"] = cross(pool[pop, a], pool[pop, b], refs)
                files["recovery_drop"] = files["pooled"] and drop(*[files["pooled"][k] for k in ("diff", "lo", "hi")])
                files["same_start"] = same_start(pool[pop, a], pool[pop, b], refs)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(summary, indent=1) + "\n")
    for pop, title in (("clean", "Clean subset (code similarity to train below 0.5), primary"), ("all", "All tasks, as originally run")):
        rows = [(name, [fmt(files[f]["solve"], *files[f]["ci"]["solve"]) if f in files else "" for f in FILES])
                for name, files in summary[pop]["models"].items()]
        table(f"{title}: solve rate", "model", rows)
        rows = [(pair, [fmt(*[files[f]["solve"][k] for k in ("diff", "lo", "hi")]) + f" p={files[f]['solve']['p_holm']:.4f}" if f in files else ""
                        for f in FILES]) for pair, files in summary[pop]["pairs"].items()]
        table(f"{title}: paired difference, Holm p", "difference", rows)
        share = lambda x: fmt(*x[:3]) if x else ""
        count = lambda x: fmt(*x[:3], 1, 2) if x else ""
        rows = [(name, [share(p["tests"]["submit_given_solved"]), count(p["tests"]["turns"]), count(p["tests"]["turns_solved"]),
                        count(p["tests"]["turns_unsolved"]), share(p["kodcode"]["recovery"]), share(p["kodcode"]["attempt"]),
                        share(p["kodcode"]["recovery_given_attempt"])])
                for name, files in summary[pop]["models"].items() for p in [files.get("pooled")] if p]
        cols = ["Submitted, of solved", "Actions", "Actions, solved", "Actions, unsolved", "Recovery", "Attempt rate", "Recovery after an attempt"]
        table(f"{title}: pooled over the five test files (first four columns) and the three KodCode test files, intervals over references", "model", rows, cols)
        rows = [(pair, [fmt(p["diff"], p["lo"], p["hi"]) + f" p={p['p']:.4f}", str(p["tasks"]), str(p["units"]),
                        p["reading"] + (", unresolved" if p["unresolved"] else ""), f"{100 * p['unmatched']:.1f}"])
                for pair, files in summary[pop]["pairs"].items() for p in [files.get("pooled")] if p]
        cols = ["Matched recovery difference", "Tasks", "References", "Reading", "Unmatched difference"]
        table(f"{title}: matched recovery pooled over the three KodCode test files, intervals over references", "difference", rows, cols)
        rows = [(name, [f"{100 * files['prompt_example'][f]:.1f} / {100 * files[f]['no_write']:.1f}" if f in files else "" for f in FILES])
                for name, files in summary[pop]["models"].items() if "prompt_example" in files]
        table(f"{title}: share of episodes that end on the system prompt's example / that never write", "model", rows)
        cell = lambda x: fmt(x["diff"], x["lo"], x["hi"]) + " " + x["reading"] if x else ""
        rows = [(pair, [cell(c.get(f)) for f in FILES + ["kodcode"]]) for pair, files in summary[pop]["pairs"].items()
                for c in [files.get("solve_minus_first_ok")] if c]
        cols = [LABELS[f] for f in FILES] + ["Three KodCode files, by reference"]
        table(f"{title}: solve rate of the first model minus first-write accuracy of the second, paired by task", "difference", rows, cols)
        rows = [(pair, [files["recovery_drop"] or "", f"{100 * s['same_first_write']:.1f}", cell(s) if "diff" in s else "", str(s.get("pairs", ""))])
                for pair, files in summary[pop]["pairs"].items() for s in [files.get("same_start")] if s]
        cols = ["Matched recovery read as a drop", "Same first write, % of episodes", "Recovery difference, same wrong first write", "Episode pairs"]
        table(f"{title}: recovery of the first model against the second on the three KodCode test files", "difference", rows, cols)


if __name__ == "__main__":
    main()
