import ast
import random

import pytest

from mswe.mutate import HELDOUT_FAMILIES, TRAIN_FAMILIES, candidates, double, mutate, normalize, sites

CODE = '''def score(nums, k):
    """Sum of the k largest values, or -1."""
    if k <= 0 or k > len(nums):
        return -1
    ordered = sorted(nums)
    total = 0
    for x in ordered[-k:]:
        total += x * 1
    return max(total, 0) if not False else total
'''


def test_families_are_disjoint():
    assert not set(TRAIN_FAMILIES) & set(HELDOUT_FAMILIES)


@pytest.mark.parametrize("family", TRAIN_FAMILIES + HELDOUT_FAMILIES)
def test_every_site_gives_valid_changed_code(family):
    ref = normalize(CODE)
    n = len(sites(ast.parse(ref), family))
    assert n > 0
    for k in range(n):
        new, info = mutate(ref, family, k)
        compile(new, "solution.py", "exec")
        assert info["family"] == family
        assert new != ref or family == "constant"


def test_docstring_is_never_deleted():
    ref = normalize(CODE)
    for k in range(len(sites(ast.parse(ref), "delete"))):
        new, _ = mutate(ref, "delete", k)
        assert "Sum of the k largest values" in new


def test_no_negative_zero_constants():
    ref = normalize("def f(a):\n    return a[-1]\n")
    outs = [mutate(ref, "constant", k)[0] for k in range(len(sites(ast.parse(ref), "constant")))]
    assert all("-0]" not in o for o in outs)


def test_variable_misuse_uses_names_defined_earlier():
    ref = normalize("def f(a, b):\n    c = a + b\n    d = c * 2\n    return d\n")
    for k in range(len(sites(ast.parse(ref), "variable"))):
        new, info = mutate(ref, "variable", k)
        if info["line"] == 2:
            assert "d" not in new.splitlines()[1]


def test_candidates_are_unique_and_reproducible():
    a = candidates(CODE, TRAIN_FAMILIES, random.Random(3))
    b = candidates(CODE, TRAIN_FAMILIES, random.Random(3))
    assert a == b
    assert len({c for c, _ in a}) == len(a)
    assert normalize(CODE) not in {c for c, _ in a}


def test_double_mutation_touches_two_lines():
    out = double(CODE, random.Random(0))
    assert out is not None
    code, info = out
    assert "+" in info["family"]
    compile(code, "solution.py", "exec")
