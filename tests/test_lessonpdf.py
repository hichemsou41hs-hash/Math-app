# -*- coding: utf-8 -*-
"""PDF of the probability page: the exercise in words matches the solution, and every formula is drawn."""
import os
import random
import re
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import lessonpdf as L  # noqa: E402
import proba as P  # noqa: E402
import proba_engine as G  # noqa: E402

EMPTY = (("", ""), (">", ""))


def args(mode, e, tree=True):
    """an example of the page -> the arguments of solve()"""
    if mode == "urn":
        num = e["show"] != "c"
        u = G.make_urn(e["kind"], e["f"], num)
        how = e["how"]
        return (e["kind"], num, tuple(e["f"].items()), e["k"], how, tuple(P.plain(G.label(u, e["k"], s, how)) for s in e["ev"]), next((t for s, t in G.variables(u, e["k"], how) if s == e["var"]), P.NO),
                [(0, 1), (0, 2), (1, 2)][e.get("pair", 0)] if len(e["ev"]) == 3 else None, e.get("ab", EMPTY[0]), e.get("cond", EMPTY[1]), e.get("target", ""), e.get("tree", P.AUTO if tree else P.NO))
    if mode == "tree":
        brs = tuple((p, tuple(f.items()), k, h, x) for p, f, k, h, x in e["br"])
        S, U, K = G.tree_specs(P._branches(e["kind"], brs))
        return (e["kind"], brs, tuple(P.plain(G.label(U, K, s)) for s in e["ev"]), G.tree_var_text(e["kind"], e["var"]) if e["var"] else P.NO, e.get("ab", EMPTY[0]), e.get("cond", EMPTY[1]), tree)
    if mode == "cond":
        return (e["sub"], tuple(e["v"].items()), bool(e.get("indep")), tree)
    if mode == "law":
        return (e["x"], e["p"], e.get("ab", EMPTY[0]), e.get("cond", EMPTY[1]))
    return ("c", e["n"], e["p"]) if e["sub"] == "c" else ("b", e["a"], e["b"], e["m"])


def check(mode, a):
    """solve and read the statement again"""
    d = P._solve(mode, a)
    s = d["stmt"]
    assert s, (mode, a)
    assert sum(q[2] for q in s["q"]) == len(d["full"]), (mode, a, [q[0] for q in s["q"]], [t for t, _ in d["full"]])
    words = [c for k, c in s["text"] if k == "text"] + [x for q in s["q"] for x in [q[0], *q[1]]]
    for t in words:
        assert t.count("$") % 2 == 0 and "None" not in t and not re.search(r"  |\.\.|،،|«»|: *\.", t), t
        assert re.search(r"[.:؛؟]$", t), t
    if mode in ("urn", "tree", "cond") and a[-1] in (False, P.NO):        # the pupil said no: nothing in the solution speaks of a tree
        for part in ("free", "full", "lock"):
            for t, its in d[part]:
                assert not re.search("شجر|فرع|فروع|مسار", " ".join([t] + [c for k, c in its if k in ("text", "ok")])), (mode, a, t)
        assert not any(re.search("شجر|فرع|فروع|مسار", t) for t in words), words
    assert "قانون الاحتمال" not in "".join(c for t, its in d["full"] + d["free"] for k, c in its if k == "svg")       # no bar chart (teacher)
    return d


RND = random.Random(17)
URNS = [("ball", {"R": "3", "B": "2", "V": "4"}, "c"), ("ball", {"": "1 1 2 3 3 3"}, "n"), ("ball", {"": "1 2 3 4 5"}, "n"), ("ball", {"R": "0 1 1", "V": "-1 2", "N": "1/2"}, "cn"), ("part", {"S": "6", "D": "1"}, "c"),
        ("people", {"H": "5", "F": "12"}, "c"), ("pupils", {"G": "4", "T": "3"}, "c"), ("card", {"J": "2 2 2", "Z": "1 5"}, "cn"), ("ball", {"R": "11", "N": "2", "J": "1", "Z": "3"}, "c")]


def some(n):
    out = []
    while len(out) < n:
        kind, f, show = RND.choice(URNS)
        k, how = RND.randint(1, 4), RND.choice(["sim", "seq", "rep"])
        u = G.make_urn(kind, f, show != "c")
        h = how if k > 1 else "sim"
        S = [s for L_ in G.specs(u, k, h).values() for s in L_]
        V = [s for s, _ in G.variables(u, k, h)]
        T = [P.AUTO, P.NO] + [t for _, t in G.tree_options(u, k, how)]
        out.append(("urn", args("urn", dict(kind=kind, show=show, f=f, k=k, how=h, ev=RND.sample(S, min(len(S), RND.randint(0, 3))), var=RND.choice(V + [None]), pair=RND.randint(0, 2), tree=RND.choice(T),
                                             ab=RND.choice([("", ""), ("2", "-3"), ("-1/2", "1")]), cond=(RND.choice(list(P.OPS)), RND.choice(["", "1", "3/2"]))))))
    return out


@pytest.mark.parametrize("mode,i", [(m, i) for m in P.EX for i in range(len(P.EX[m]))])
@pytest.mark.parametrize("tree", [True, False])
def test_examples(mode, i, tree):
    a = args(mode, P.EX[mode][i][1], tree)
    d = check(mode, a)
    L.MISSED.clear()
    b = L.make("الاحتمالات", d["stmt"], d["full"])
    assert b.startswith(b"%PDF") and len(b) > 20000 and not L.MISSED


def test_words_of_many_exercises():
    for m, a in some(400):
        check(m, a)


def test_words_of_trees():
    for kind, cols in (("ball", "RBV"), ("part", "SD"), ("people", "HF"), ("parity", "PI")):
        for first in (False, True):
            for k1, k2 in ((1, 1), (2, 2), (2, 3)):
                br = [("2/5", {c: str(3 + j) for j, c in enumerate(cols)}, k1, "sim", cols[0] if first else None), ("3/5", {c: str(5 - j) for j, c in enumerate(cols)}, k2, "rep", cols[1] if first else None)]
                S = G.tree_specs(P._branches(kind, [(p, tuple(f.items()), k, h, x) for p, f, k, h, x in br]))[0]
                for ev in ([], S[:1], S[1:3]):
                    for yes in (True, False):
                        check("tree", args("tree", dict(kind=kind, br=br, ev=ev, var=("cnt", cols[0])), yes))


def test_words_of_the_other_kinds():
    for v in ({"p1": "1/4", "q1": "1/2", "q2": "0"}, {"p1": "1/4", "q1": "0", "q2": "0"}, {"p2": "0,3", "q1": "1", "q2": "1"}, {"q1": "1/2", "q2": "1/3", "pb": "2/5"}):
        check("cond", ("t2", tuple(v.items()), False, True))
        check("cond", ("t2", tuple(v.items()), False, False))
    for v, ind in (({"A": "1/2", "B": "1/3", "I": "1/6", "U": "2/3"}, True), ({"A": "1/2", "AB": "1/3", "BA": "1/4"}, False), ({"A": "1", "B": "1/3", "I": "1/3"}, False)):
        check("cond", ("ev", tuple(v.items()), ind, True))
        check("cond", ("ev", tuple(v.items()), ind, False))
    for x, p in (("1 2 3", "a 2a 3a"), ("a 2", "1/2 1/2"), ("a 2a", "1/3 2/3")):
        check("law", (x, p, ("2", "1"), (">", "1")))
    for n, p in ((3, 5), (1, 1), (2, 1), (2, 2), (12, 11), (30, 4)):
        check("count", ("c", n, p))


def test_many_files():
    L.MISSED.clear()
    for m, a in some(25):
        d = P._solve(m, a)
        assert L.make("الاحتمالات", d["stmt"], d["full"]).startswith(b"%PDF")
    assert not L.MISSED
