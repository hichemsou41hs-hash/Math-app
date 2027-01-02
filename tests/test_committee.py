# -*- coding: utf-8 -*-
"""Committees (teacher 2027-01-02): people are chosen, never drawn from a bag like balls; the picture shows men and women."""
import re

import pytest

import proba
import proba_engine as G
import proba_text as T

BALLS = re.compile("سحب|كري|كيس|إرجاع|آن واحد|التوالي|شخص|أشخاص|عناصر متماثلة|المسحوب|عنصر")


def words(r, st):
    out = [t for t, _ in r["free"] + r["full"] + r.get("lock", [])] + [q for q, *_ in st["q"]] + [s for _, L, _ in st["q"] for s in L]
    return out + [str(c) for _, its in r["free"] + r["full"] + r.get("lock", []) for _, c in its] + [str(c) for _, c in st["text"]]


@pytest.mark.parametrize("kind,f", [("people", {"H": "7", "F": "5"}), ("pupils", {"G": "4", "T": "3"}), ("people", {"H": "3", "F": "n+2"})])
@pytest.mark.parametrize("k,how", [(1, "sim"), (2, "sim"), (2, "seq"), (3, "sim"), (3, "seq"), (4, "seq")])
def test_no_word_of_balls(kind, f, k, how):
    u = G.make_urn(kind, f, False)
    S = [s for L in G.specs(u, k, how).values() for s in L]
    for var, t in G.variables(u, k, how):
        for i in range(0, len(S), 3):
            ev = S[i:i + (1 if u.sym else 3)]
            r = G.analyse_urn(u, k, how, ev, var)
            st = T.urn(u, k, how, [G.event(u, k, s, how) for s in ev], t, None, None, None, None, r)
            W = words(r, st)
            assert not [w for w in W if BALLS.search(w)]
            pics = [c for q, c in r["free"][0][1] + st["text"] if q == "svg"]
            assert len(pics) == 2 and all(("لجنة من" in c) == (k > 1) for c in pics)
            if k > 1:
                assert any("لجنة من" in w for w in W) and any("رئيس" in w for w in W) == (how == "seq")


@pytest.mark.parametrize("first", [False, True])
@pytest.mark.parametrize("how", ["sim", "seq"])
def test_groups(first, how):
    how = "sim" if first else how
    brs = (("1/2", (("H", "4"), ("F", "3")), 2, how, "H" if first else None), ("1/2", (("H", "2"), ("F", "5")), 2, how, "F" if first else None))
    bs = proba._branches("people", brs)
    for tree in (True, False):
        for s in G.tree_specs(bs)[0]:
            r = G.analyse_tree(bs, [s], ("ncol",), tree=tree)
            assert not [w for w in words(r, T.branches(bs, [s], G.tree_var_text("people", ("ncol",)), None, None, r, tree)) if BALLS.search(w)]


def test_sentences():
    u = G.make_urn("people", {"H": "7", "F": "5"}, False)
    t = lambda k, s, how="sim": G.event(u, k, s, how).text
    assert t(3, ("cnt", "H", "ge", 1)) == "اللجنة تضم رجلًا على الأقل"
    assert t(3, ("cnt", "F", "eq", 1)) == "اللجنة تضم امرأة واحدة فقط"
    assert t(3, ("cnt", "H", "eq", 3)) == "أعضاء اللجنة كلهم رجال"
    assert t(2, ("cnt", "F", "eq", 2)) == "عضوا اللجنة امرأتان"
    assert t(3, ("cnt", "H", "eq", 0)) == "اللجنة لا تضم أي رجل"
    assert t(3, ("pos", 1, "F"), "seq") == "نائب الرئيس امرأة"
    assert G.label(G.make_urn("ball", {"R": "3", "V": "2"}, False), 2, ("cnt", "R", "ge", 1)) == "كرية حمراء على الأقل"


def test_members_of_the_picture():
    import proba_draw as D
    assert D._example(["H"] * 7 + ["F"] * 5, 3) == ["H", "F", "H"]
    assert D._example(["H"] + ["F"] * 3, 4) == ["H", "F", "F", "F"]
    u = G.make_urn("people", {"H": "35", "F": "25"}, False)
    assert G.picture(u, k=5, how="seq").count('fill="#2A2320"') == 2 * 65       # two eyes each: 60 people and a committee of 5


def test_page_offers_two_kinds_of_committee():
    from streamlit.testing.v1 import AppTest

    def app():
        import proba
        proba.page()
    at = AppTest.from_function(app, default_timeout=60).run()
    at.radio(key="pb_how").set_value("rep").run()          # a choice that a committee does not have
    at.selectbox(key="pb_kind").set_value("people").run()
    assert not at.exception and list(at.radio(key="pb_how").options) and len(at.radio(key="pb_how").options) == 2
    assert at.radio(key="pb_how").value == "sim" and at.number_input(key="pb_k").label == "عدد أعضاء اللجنة"
    at.selectbox(key="pb_kind").set_value("ball").run()
    assert not at.exception and len(at.radio(key="pb_how").options) == 3
    at.radio(key="pb_mode").set_value("tree").run()
    at.radio(key="pb_tsel").set_value("p").run()
    at.selectbox(key="pb_tkind").set_value("people").run()
    at.toggle(key="pb_first").set_value(True).run()
    assert not at.exception
