import ast
import builtins

TRAIN_FAMILIES = ("compare", "arith", "constant", "boolean", "delete")
HELDOUT_FAMILIES = ("variable", "call")

CMP = {
    ast.Lt: [ast.LtE, ast.Gt], ast.LtE: [ast.Lt, ast.GtE], ast.Gt: [ast.GtE, ast.Lt], ast.GtE: [ast.Gt, ast.LtE],
    ast.Eq: [ast.NotEq], ast.NotEq: [ast.Eq], ast.In: [ast.NotIn], ast.NotIn: [ast.In], ast.Is: [ast.IsNot],
    ast.IsNot: [ast.Is]
}
ARITH = {
    ast.Add: [ast.Sub], ast.Sub: [ast.Add], ast.Mult: [ast.FloorDiv, ast.Add], ast.FloorDiv: [ast.Div, ast.Mod],
    ast.Div: [ast.FloorDiv, ast.Mult], ast.Mod: [ast.FloorDiv], ast.Pow: [ast.Mult], ast.LShift: [ast.RShift],
    ast.RShift: [ast.LShift], ast.BitAnd: [ast.BitOr], ast.BitOr: [ast.BitAnd], ast.BitXor: [ast.BitOr]
}
CALLS = {"min": "max", "max": "min", "any": "all", "all": "any", "floor": "ceil", "ceil": "floor"}
METHODS = {
    "lower": "upper", "upper": "lower", "startswith": "endswith", "endswith": "startswith", "lstrip": "rstrip",
    "rstrip": "lstrip", "isupper": "islower", "islower": "isupper", "isdigit": "isalpha", "isalpha": "isdigit",
    "find": "rfind", "rfind": "find", "append": "extend", "extend": "append", "keys": "values", "values": "keys",
    "appendleft": "append", "popleft": "pop", "remove": "discard", "floor": "ceil", "ceil": "floor"
}
STMTS = (ast.Assign, ast.AugAssign, ast.AnnAssign, ast.Expr, ast.If, ast.For, ast.While, ast.Continue, ast.Break)
BUILTIN_NAMES = set(dir(builtins))


def _functions(tree):
    return [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]


def _in_functions(tree):
    seen = set()
    for fn in _functions(tree):
        for n in ast.walk(fn):
            if id(n) not in seen:
                seen.add(id(n))
                yield fn, n


def _is_docstring(stmt, body):
    return body and stmt is body[0] and isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant) and isinstance(stmt.value.value, str)


def _locals(fn):
    params = {a.arg for a in fn.args.args + fn.args.posonlyargs + fn.args.kwonlyargs}
    first = {}
    for n in ast.walk(fn):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
            first[n.id] = min(first.get(n.id, n.lineno), n.lineno)
    return params, first


def _defined_before(fn_locals, line):
    params, first = fn_locals
    return params | {k for k, v in first.items() if v < line}


def sites(tree, family):
    out = []
    nodes = list(_in_functions(tree))
    if family == "compare":
        for _, n in nodes:
            if isinstance(n, ast.Compare):
                for i, op in enumerate(n.ops):
                    for alt in CMP.get(type(op), []):
                        out.append((n, ("cmp", i, alt)))
    elif family == "arith":
        for _, n in nodes:
            if isinstance(n, (ast.BinOp, ast.AugAssign)):
                for alt in ARITH.get(type(n.op), []):
                    out.append((n, ("op", alt)))
    elif family == "constant":
        negated = {id(n.operand) for _, n in nodes if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub)}
        for _, n in nodes:
            if isinstance(n, ast.Constant) and type(n.value) is int:
                out.append((n, ("const", n.value + 1)))
                if not (id(n) in negated and n.value == 1):
                    out.append((n, ("const", n.value - 1)))
    elif family == "boolean":
        for _, n in nodes:
            if isinstance(n, ast.BoolOp):
                out.append((n, ("boolop", ast.Or if isinstance(n.op, ast.And) else ast.And)))
            elif isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not):
                out.append((n, ("unnot",)))
            elif isinstance(n, (ast.If, ast.While)):
                out.append((n, ("negate",)))
            elif isinstance(n, ast.Constant) and type(n.value) is bool:
                out.append((n, ("const", not n.value)))
    elif family == "delete":
        for _, n in nodes:
            for field in ("body", "orelse"):
                body = getattr(n, field, None)
                if not isinstance(body, list) or len(body) < 2:
                    continue
                for i, st in enumerate(body):
                    if isinstance(st, STMTS) and not _is_docstring(st, body):
                        out.append((n, ("delete", field, i)))
    elif family == "variable":
        cache = {}
        for fn, n in nodes:
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
                if id(fn) not in cache:
                    cache[id(fn)] = _locals(fn)
                params, first = cache[id(fn)]
                if n.id in params or n.id in first:
                    for alt in sorted(_defined_before(cache[id(fn)], n.lineno) - {n.id} - BUILTIN_NAMES):
                        out.append((n, ("rename", alt)))
    elif family == "call":
        for _, n in nodes:
            if not isinstance(n, ast.Call):
                continue
            f = n.func
            if isinstance(f, ast.Name) and f.id in CALLS:
                out.append((n, ("callname", CALLS[f.id])))
            elif isinstance(f, ast.Attribute) and f.attr in METHODS:
                out.append((n, ("method", METHODS[f.attr])))
            if (isinstance(f, ast.Name) and f.id == "sorted") or (isinstance(f, ast.Attribute) and f.attr == "sort"):
                out.append((n, ("reverse",)))
    else:
        raise ValueError(family)
    return out


def _apply(node, edit):
    kind = edit[0]
    if kind == "cmp":
        node.ops[edit[1]] = edit[2]()
    elif kind in ("op", "boolop"):
        node.op = edit[1]()
    elif kind == "const":
        node.value = edit[1]
    elif kind == "unnot":
        return node.operand
    elif kind == "negate":
        node.test = ast.UnaryOp(op=ast.Not(), operand=node.test)
    elif kind == "delete":
        getattr(node, edit[1]).pop(edit[2])
    elif kind == "rename":
        node.id = edit[1]
    elif kind == "callname":
        node.func.id = edit[1]
    elif kind == "method":
        node.func.attr = edit[1]
    elif kind == "reverse":
        kws = [k for k in node.keywords if k.arg == "reverse"]
        if kws:
            node.keywords.remove(kws[0])
        else:
            node.keywords.append(ast.keyword(arg="reverse", value=ast.Constant(True)))
    return None


class _Swap(ast.NodeTransformer):
    def __init__(self, old, new):
        self.old, self.new = old, new

    def visit(self, node):
        if node is self.old:
            return self.new
        return super().visit(node)


def describe(edit):
    kind = edit[0]
    names = {
        "cmp": lambda: f"comparison operator changed to {edit[2].__name__}",
        "op": lambda: f"arithmetic operator changed to {edit[1].__name__}",
        "boolop": lambda: f"boolean operator changed to {edit[1].__name__}",
        "const": lambda: f"constant changed to {edit[1]!r}",
        "unnot": lambda: "negation removed",
        "negate": lambda: "condition negated",
        "delete": lambda: "statement deleted",
        "rename": lambda: f"variable replaced with {edit[1]}",
        "callname": lambda: f"call replaced with {edit[1]}",
        "method": lambda: f"method replaced with {edit[1]}",
        "reverse": lambda: "sort order flipped"
    }
    return names[kind]()


def mutate(code, family, k):
    tree = ast.parse(code)
    found = sites(tree, family)
    node, edit = found[k]
    lineno = getattr(getattr(node, edit[1])[edit[2]] if edit[0] == "delete" else node, "lineno", None)
    repl = _apply(node, edit)
    if repl is not None:
        tree = _Swap(node, repl).visit(tree)
    ast.fix_missing_locations(tree)
    return ast.unparse(tree), {"family": family, "edit": describe(edit), "line": lineno}


def candidates(code, families, rng, per_family=6):
    ref = ast.unparse(ast.parse(code))
    out = []
    for fam in families:
        n = len(sites(ast.parse(ref), fam))
        seen = set()
        for k in rng.sample(range(n), min(n, per_family * 3)):
            try:
                new, info = mutate(ref, fam, k)
                compile(new, "solution.py", "exec")
            except (SyntaxError, ValueError, TypeError):
                continue
            if new != ref and new not in seen:
                seen.add(new)
                out.append((new, info))
            if len(seen) >= per_family:
                break
    return out


def double(code, rng, families=TRAIN_FAMILIES, tries=20):
    ref = ast.unparse(ast.parse(code))
    for _ in range(tries):
        f1, f2 = rng.choice(families), rng.choice(families)
        n1 = len(sites(ast.parse(ref), f1))
        if not n1:
            continue
        mid, a = mutate(ref, f1, rng.randrange(n1))
        n2 = len(sites(ast.parse(mid), f2))
        if not n2:
            continue
        new, b = mutate(mid, f2, rng.randrange(n2))
        if new != ref and new != mid and a["line"] != b["line"]:
            return new, {"family": f"{f1}+{f2}", "edit": f"{a['edit']} and {b['edit']}", "line": a["line"]}
    return None


def normalize(code):
    return ast.unparse(ast.parse(code))

