import argparse
import ast
import collections
import hashlib
import json
import math
import random
import re
import sys
import time
from pathlib import Path

import pandas as pd

from mswe.mutate import HELDOUT_FAMILIES, TRAIN_FAMILIES, candidates, double, normalize
from mswe.sandbox import run_batch

SAFE_NODES = (ast.Expression, ast.Constant, ast.List, ast.Tuple, ast.Set, ast.Dict, ast.UnaryOp, ast.USub, ast.UAdd,
              ast.Name, ast.Load, ast.BinOp, ast.Add, ast.Sub, ast.Call)
SAFE_CALLS = {"float", "set", "frozenset", "tuple", "complex"}
SAFE_ENV = {"inf": math.inf, "nan": math.nan, "float": float, "set": set, "frozenset": frozenset, "tuple": tuple,
            "complex": complex, "__builtins__": {}}
SLOW = 0.5


def passes(x):
    return x["passed"] == x["total"] and max((t.get("secs", 0.0) for t in x["results"]), default=0.0) <= SLOW


def safe_value(node):
    for n in ast.walk(node):
        if not isinstance(n, SAFE_NODES):
            raise ValueError(type(n).__name__)
        if isinstance(n, ast.Name) and n.id not in SAFE_ENV:
            raise ValueError(n.id)
        if isinstance(n, ast.Call) and not (isinstance(n.func, ast.Name) and n.func.id in SAFE_CALLS):
            raise ValueError("call")
    return eval(compile(ast.Expression(node), "<data>", "eval"), dict(SAFE_ENV))


def roundtrips(x):
    try:
        y = eval(repr(x), {"inf": math.inf, "nan": math.nan})
    except Exception:
        return False
    return repr(y) == repr(x)


def io_test(entry, args, expected):
    if not all(roundtrips(a) for a in args) or not roundtrips(expected):
        return None
    return {"call": f"{entry}({', '.join(repr(a) for a in args)})", "expected": repr(expected)}


def assert_tests(src, entry, fn_alias=None):
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return []
    names = {entry, fn_alias} - {None}
    out = []
    for st in ast.walk(tree):
        if not (isinstance(st, ast.Assert) and isinstance(st.test, ast.Compare) and len(st.test.ops) == 1
                and isinstance(st.test.ops[0], ast.Eq)):
            continue
        call, exp = st.test.left, st.test.comparators[0]
        if not (isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id in names) or call.keywords:
            continue
        try:
            t = io_test(entry, [safe_value(a) for a in call.args], safe_value(exp))
        except (ValueError, SyntaxError, TypeError):
            continue
        if t:
            out.append(t)
    return out


def plus_tests(src, entry):
    tree = ast.parse(src)
    found, atol = {}, None
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and n.targets[0].id in ("inputs", "results"):
            found[n.targets[0].id] = n.value
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "assertion" and len(n.args) == 3:
            atol = safe_value(n.args[2])
    if set(found) != {"inputs", "results"} or atol is None:
        return None, None
    inputs, results = safe_value(found["inputs"]), safe_value(found["results"])
    tests = [io_test(entry, list(i), r) for i, r in zip(inputs, results)]
    if len(inputs) != len(results) or not tests or any(t is None for t in tests):
        return None, None
    return tests, float(atol)


def grams(text, n=5):
    w = re.findall(r"[a-z0-9]+", text.lower())
    return {" ".join(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}


def stdlib_only(code):
    for n in ast.walk(ast.parse(code)):
        mods = []
        if isinstance(n, ast.Import):
            mods = [a.name for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            mods = [n.module or ""]
        if any(m.split(".")[0] not in sys.stdlib_module_names for m in mods):
            return False
    return True


class DSU:
    def __init__(self, n):
        self.p = list(range(n))

    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        self.p[self.find(a)] = self.find(b)


def benchmark_grams(raw):
    out = []
    for split in ("train", "test", "validation", "prompt"):
        out += [grams(t) for t in pd.read_parquet(raw / f"mbpp/{split}.parquet")["text"]]
    out += [grams(t) for t in pd.read_parquet(raw / "humanevalpack/python.parquet")["docstring"]]
    return [g for g in out if g]


def contaminated(qgrams, bench, index):
    hits = collections.Counter()
    for g in qgrams:
        for b in index.get(g, ()):
            hits[b] += 1
    return any(c / len(bench[b]) >= 0.5 for b, c in hits.items())


def load_kodcode(raw, max_lines):
    df = pd.read_parquet(raw / "kodcode/train-00000.parquet")
    bench = benchmark_grams(raw)
    index = collections.defaultdict(list)
    for i, g in enumerate(bench):
        for x in g:
            index[x].append(i)
    stats = collections.Counter()
    rows = []
    for r in df.itertuples():
        info = list(r.test_info)
        if len(info) != 1:
            stats["not_single_function"] += 1
            continue
        entry = info[0]["function_name"]
        try:
            ref = normalize(r.solution)
        except SyntaxError:
            stats["bad_solution"] += 1
            continue
        if not stdlib_only(ref) or not (4 <= len(ref.splitlines()) <= max_lines):
            stats["imports_or_length"] += 1
            continue
        if f"def {entry}(" not in ref:
            stats["entry_missing"] += 1
            continue
        tests = assert_tests(r.test, entry)
        uniq = list({t["call"]: t for t in tests}.values())
        if len(uniq) < 6:
            stats["few_tests"] += 1
            continue
        q = grams(r.question)
        if r.benchmark_similarity >= 0.9 or contaminated(q, bench, index):
            stats["benchmark_overlap"] += 1
            continue
        rows.append({"problem_id": r.question_id, "subset": r.subset, "entry": entry, "prompt": r.question.strip(),
                     "reference": ref, "tests": uniq, "grams": q})
        stats["kept"] += 1
    return rows, stats


def clusters(rows):
    dsu = DSU(len(rows))
    by_name = {}
    for i, r in enumerate(rows):
        if r["entry"] in by_name:
            dsu.union(i, by_name[r["entry"]])
        by_name[r["entry"]] = i
    index = collections.defaultdict(list)
    for i, r in enumerate(rows):
        for g in r["grams"]:
            index[g].append(i)
    for i, r in enumerate(rows):
        hits = collections.Counter()
        for g in r["grams"]:
            posting = index[g]
            if len(posting) <= 50:
                hits.update(j for j in posting if j > i)
        for j, c in hits.items():
            if c / (len(r["grams"]) + len(rows[j]["grams"]) - c) >= 0.5:
                dsu.union(i, j)
    groups = collections.defaultdict(list)
    for i in range(len(rows)):
        groups[dsu.find(i)].append(i)
    return list(groups.values())


def verify_refs(rows, workers):
    res = run_batch([dict(code=r["reference"], tests=r["tests"], timeout=30.0) for r in rows], workers)
    ok = [dict(r, timeout=max(10.0, round(5 * x["secs"], 1))) for r, x in zip(rows, res) if passes(x)]
    slow = sum(x["passed"] == x["total"] for x in res) - len(ok)
    print(f"kodcode references passing all tests: {len(ok)}/{len(rows)} ({slow} more too slow on a test)", flush=True)
    return ok


def pick_bugs(rows, split, families, rng, workers, multi=False):
    jobs, owners = [], []
    for i, r in enumerate(rows):
        if multi:
            cands = [m for m in (double(r["reference"], rng) for _ in range(4)) if m]
        else:
            cands = candidates(r["reference"], families, rng, per_family=3)
        for code, info in cands:
            jobs.append(dict(code=code, tests=r["visible"], atol=r["atol"], timeout=10.0))
            owners.append((i, code, info))
    res = run_batch(jobs, workers)
    valid = collections.defaultdict(list)
    for (i, code, info), x in zip(owners, res):
        timeouts = any(t.get("error") == "Timeout" for t in x["results"]) or x["load_error"] == "Timeout"
        if x["passed"] < x["total"] and not timeouts and x["load_error"] is None:
            valid[i].append((code, info))
    out = []
    for i, r in enumerate(rows):
        if not valid[i]:
            continue
        fams = sorted({info["family"] for _, info in valid[i]})
        fam = rng.choice(fams)
        code, info = rng.choice([v for v in valid[i] if v[1]["family"] == fam])
        out.append(task(r, split, code, info))
    return out


def task(r, split, buggy, bug):
    h = hashlib.sha1(buggy.encode()).hexdigest()[:8]
    return {"id": f"{r['source']}/{r['problem_id']}/{bug['family']}/{h}", "source": r["source"], "split": split,
            "problem_id": r["problem_id"], "entry": r["entry"], "prompt": r["prompt"], "reference": r["reference"],
            "buggy": buggy, "bug": bug, "visible": r["visible"], "hidden": r["hidden"], "atol": r["atol"],
            "timeout": r.get("timeout", 20.0)}


def kodcode_splits(rows, rng, n_test, n_val, n_train):
    groups = clusters(rows)
    rng.shuffle(groups)
    split = {"test": [], "val": [], "train": []}
    for g in groups:
        if len(g) <= 3 and len(split["test"]) < n_test:
            split["test"] += g
        elif len(g) <= 3 and len(split["val"]) < n_val:
            split["val"] += g
        else:
            split["train"] += g
    for k, n in (("test", n_test), ("val", n_val), ("train", n_train)):
        idx = sorted(split[k])
        rng.shuffle(idx)
        split[k] = [rows[i] for i in idx[:n]]
    big = max(len(g) for g in groups)
    print(f"{len(groups)} clusters over {len(rows)} problems, largest {big}", flush=True)
    return split


def mbppplus(raw):
    df = pd.read_parquet(raw / "mbppplus/test.parquet")
    rows, drop = [], collections.Counter()
    for r in df.itertuples():
        try:
            ref = normalize(r.code)
            defs = {n.name for n in ast.parse(ref).body if isinstance(n, ast.FunctionDef)}
            calls = [n.func.id for n in ast.walk(ast.parse(r.test_list[0])) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)]
            entry = next(c for c in calls if c in defs)
            hidden, atol = plus_tests(r.test, entry)
        except (SyntaxError, ValueError, StopIteration):
            drop["parse"] += 1
            continue
        if hidden is None or not stdlib_only(ref):
            drop["tests_or_imports"] += 1
            continue
        visible = assert_tests("\n".join(r.test_list), entry)[:3] or hidden[:3]
        rows.append({"source": "mbppplus", "problem_id": str(r.task_id), "entry": entry, "prompt": r.prompt.strip(),
                     "reference": ref, "visible": visible, "hidden": hidden, "atol": atol})
    print(f"mbppplus: {len(rows)} problems parsed, dropped {dict(drop)}", flush=True)
    return rows


def humanevalfix(raw):
    pack = pd.read_parquet(raw / "humanevalpack/python.parquet")
    plus = {r.task_id.split("/")[1]: r for r in pd.read_parquet(raw / "humanevalplus/test.parquet").itertuples()}
    rows, drop = [], collections.Counter()
    for r in pack.to_dict("records"):
        num = r["task_id"].split("/")[1]
        entry = r["entry_point"]
        hidden, atol = plus_tests(plus[num].test, entry)
        if hidden is None:
            drop["plus_tests"] += 1
            continue
        visible, source = assert_tests(r["test"], entry), "test"
        if not visible:
            visible, source = assert_tests(r["example_test"], entry), "example_test"
        if not visible:
            visible, source = hidden[:3], "hidden_head"
        prefix = (r["import"].strip() + "\n\n" if r["import"].strip() else "") + r["declaration"]
        rows.append({"source": "humanevalfix", "problem_id": num, "entry": entry, "prompt": r["docstring"].strip(),
                     "reference": prefix + r["canonical_solution"], "buggy": prefix + r["buggy_solution"],
                     "bug": {"family": r["bug_type"], "edit": r["failure_symptoms"], "line": None},
                     "visible": visible, "hidden": hidden, "atol": atol, "visible_source": source})
    print(f"humanevalfix: {len(rows)} problems parsed, dropped {dict(drop)}", flush=True)
    return rows


def set_timeouts(rows, workers):
    t0 = time.time()
    res = run_batch([dict(code=r["reference"], tests=r["hidden"], atol=r["atol"], timeout=120.0) for r in rows], workers)
    out = [dict(r, timeout=max(10.0, round(5 * x["secs"], 1))) for r, x in zip(rows, res) if passes(x)]
    slow = sum(x["passed"] == x["total"] for x in res) - len(out)
    print(f"hidden-suite reference check: {len(out)}/{len(rows)} pass, {slow} more too slow on a test ({time.time() - t0:.0f}s)", flush=True)
    return out


def write(path, tasks):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for t in tasks:
            f.write(json.dumps(t, ensure_ascii=False) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="data/raw")
    ap.add_argument("--out", default="data/benchmark")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--n-train", type=int, default=3000)
    ap.add_argument("--n-val", type=int, default=200)
    ap.add_argument("--n-test", type=int, default=500)
    ap.add_argument("--max-lines", type=int, default=40)
    ap.add_argument("--workers", type=int, default=None)
    args = ap.parse_args()
    raw, out = Path(args.raw), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(args.seed)

    rows, stats = load_kodcode(raw, args.max_lines)
    print(f"kodcode filter: {dict(stats)}", flush=True)
    rows = verify_refs([dict(r, atol=0.0) for r in rows], args.workers)
    split = kodcode_splits(rows, rng, args.n_test, args.n_val, args.n_train)
    for k in split:
        for r in split[k]:
            r.update(source="kodcode", visible=r["tests"][:3], hidden=r["tests"])
            del r["grams"], r["tests"]

    files = {
        "train": pick_bugs(split["train"], "train", TRAIN_FAMILIES, rng, args.workers),
        "val": pick_bugs(split["val"], "val", TRAIN_FAMILIES, rng, args.workers),
        "test_id": pick_bugs(split["test"], "test_id", TRAIN_FAMILIES, rng, args.workers),
        "test_heldout_ops": pick_bugs(split["test"], "test_heldout_ops", HELDOUT_FAMILIES, rng, args.workers),
        "test_multi": pick_bugs(split["test"], "test_multi", TRAIN_FAMILIES, rng, args.workers, multi=True)
    }
    mb = set_timeouts(mbppplus(raw), args.workers)
    files["mbppplus"] = pick_bugs(mb, "mbppplus", TRAIN_FAMILIES, rng, args.workers)
    hef = set_timeouts(humanevalfix(raw), args.workers)
    res = run_batch([dict(code=r["buggy"], tests=r["visible"], atol=r["atol"], timeout=10.0) for r in hef], args.workers)
    hef = [r for r, x in zip(hef, res) if x["passed"] < x["total"] or x["load_error"]]
    print(f"humanevalfix: {len(hef)} bugs fail a visible test", flush=True)
    files["humanevalfix"] = [dict(task(r, "humanevalfix", r["buggy"], r["bug"]), visible_source=r["visible_source"]) for r in hef]

    summary = {}
    for name, tasks in files.items():
        write(out / f"{name}.jsonl", tasks)
        summary[name] = {"tasks": len(tasks), "families": dict(collections.Counter(t["bug"]["family"] for t in tasks)),
                         "mean_hidden": round(sum(len(t["hidden"]) for t in tasks) / max(1, len(tasks)), 1)}
        print(name, summary[name], flush=True)
    splits = {k: {t["problem_id"] for t in v} for k, v in files.items() if not k.startswith(("mbpp", "human"))}
    assert not splits["train"] & (splits["val"] | splits["test_id"]), "problem leak across splits"
    (out / "summary.json").write_text(json.dumps({"seed": args.seed, "kodcode_filter": dict(stats), "files": summary}, indent=1) + "\n")


if __name__ == "__main__":
    main()
