# -*- coding: utf-8 -*-
"""The page of probability: one urn, several urns (tree), conditional probability, a law, counting -> drawing (free), then the solution step by step."""
import re

import streamlit as st

import icons
import lessonexport
import lessonpdf
import lessonui as ui
import mathguard
import proba_engine as G
import proba_text as T
import proba_words as W
from proba_words import Bad

MODES = {"urn": "كيس أو لجنة  \nحوادث و $X$", "tree": "عدة أكياس  \n$P_{U_1}(A)$", "cond": "احتمال شرطي  \n$P_A(B)$", "law": "قانون احتمال  \n$E(X)$، $\\alpha$", "count": "العدّ  \n$C_n^p$، $A_n^p$، $(a+b)^n$"}
KIND = {"ball": "كريات", "card": "بطاقات", "part": "قطع (سليمة / معيبة)", "people": "لجنة: رجال ونساء", "pupils": "لجنة: تلاميذ وتلميذات"}
TKIND = {"ball": "كريات ملوّنة", "parity": "أرقام زوجية / فردية", "part": "قطع (سليمة / معيبة)", "people": "لجنة: رجال ونساء"}
SHOW = {"c": "الألوان فقط", "cn": "ألوان وأرقام", "n": "أرقام فقط"}
HOW = {"sim": "في آن واحد", "seq": "على التوالي  \nدون إرجاع", "rep": "على التوالي  \nمع الإرجاع"}
HOWP = {"sim": "لجنة دون مهام  \nالترتيب غير مهم", "seq": "لجنة بمهام  \nرئيس، نائب…"}      # people are chosen, not drawn
HOWP1 = {"sim": "لجنة دون مهام", "seq": "لجنة بمهام (رئيس، نائب…)"}
HOW1 = {"sim": "في آن واحد", "seq": "على التوالي دون إرجاع", "rep": "على التوالي مع الإرجاع"}
OPS = {">": "X >", "≥": "X ≥", "<": "X <", "≤": "X ≤"}
OPT = {">": ">", "≥": r"\geqslant", "<": "<", "≤": r"\leqslant"}
NO = "بلا"
AUTO = "تلقائيًا حسب الأسئلة"
ALL = [c for c in W.COLOURS]

# examples of the Bac; events and X are given by their specs
I = W.sp.Integer
EX = {
    "urn": [("علوم  \n2026", dict(kind="ball", show="n", f={"": "1×2 2×4 3×3"}, k=3, how="sim", ev=[("samen",), ("diffn",), ("sum", "even", None)], var=("nt", I(2)), pair=1)),
            ("تقني  \n2026", dict(kind="ball", show="cn", f={"B": "0 2", "R": "0 1 2 3", "V": "1 2 3 4"}, k=3, how="sim", ev=[("same",), ("sum", "ge", I(8)), ("cnt", "R", "ge", 1)], var=("nt", "odd"))),
            ("علوم  \n2023", dict(kind="ball", show="cn", f={"B": "1 1 2", "R": "1 2 2", "V": "1 2 2 2"}, k=2, how="sim", ev=[("same",), ("nt", "even", "eq", 2), ("cnt", "V", "ge", 1)], var=("sum",))),
            ("علوم  \n2024", dict(kind="part", show="c", f={"S": "3", "D": "2"}, k=3, how="rep", ev=[("pos", 0, "S"), ("pos", 2, "S"), ("cnt", "S", "eq", 1)], var=("cnt", "S"))),
            ("تعيين $n$  \n2026", dict(kind="ball", show="c", f={"R": "7", "B": "n+2"}, k=2, how="seq", ev=[("cnt", "B", "eq", 0)], var=None, target="1/5")),
            ("رياضيات  \n2021", dict(kind="people", show="c", f={"H": "3", "F": "4"}, k=2, how="seq", ev=[("same",), ("notsame",)], var=("cnt", "H"))),
            ("تقني  \n2024", dict(kind="ball", show="c", f={"B": "4", "R": "3", "V": "2"}, k=3, how="sim", ev=[("same",), ("diff",), ("cnt", "B", "ge", 1)], var=("ncol",), ab=("84", "1837"))),
            ("رياضيات  \n2018", dict(kind="ball", show="cn", f={"R": "1 1 2 2 2", "V": "-3 2 3", "B": "-1"}, k=4, how="sim", ev=[("same",), ("sum", "eq", I(0)), ("cnt", "B", "le", 1)], var=("rest", "V")))],
    "tree": [("علوم  \n2025", dict(kind="ball", cols=["R", "V"], br=[("2/5", {"R": "2", "V": "3"}, 2, "sim", "R"), ("3/5", {"R": "3", "V": "3"}, 2, "sim", "V")], first=True, ev=[("same",), ("cnt", "V", "ge", 1)], var=("cnt", "R"),
                                       u=({"R": "2", "V": "3"}, {"R": "3", "V": "2"}), rules={"R": ("back1", 2, "sim"), "V": ("to2", 2, "sim")})),
             ("علوم  \n2020", dict(kind="ball", cols=["R", "N"], br=[("1/3", {"R": "4", "N": "6"}, 2, "sim", None), ("2/3", {"R": "5", "N": "3"}, 2, "sim", None)], ev=[("same",), ("notsame",)], var=("cnt", "R"))),
             ("علوم  \n2023", dict(kind="parity", cols=["I", "P"], br=[("1/2", {"I": "4", "P": "1"}, 2, "sim", None), ("1/2", {"I": "2", "P": "2"}, 2, "sim", None)], ev=[], var=None)),
             ("رياضيات  \n2024", dict(kind="ball", cols=["R", "V"], br=[("2/5", {"R": "4", "V": "2"}, 1, "sim", None), ("1/5", {"R": "4", "V": "2"}, 2, "sim", None), ("2/5", {"R": "4", "V": "2"}, 3, "sim", None)], ev=[], var=("ncol",))),
             ("رياضيات  \n2025", dict(kind="ball", cols=["R", "B", "V"], br=[("2/3", {"R": "3", "B": "4", "V": "5"}, 3, "sim", None), ("1/3", {"R": "4", "B": "3", "V": "0"}, 3, "seq", None)], ev=[("same",), ("diff",)], var=("ncol",))),
             ("رياضيات  \n2026", dict(kind="ball", cols=["R", "V"], br=[("2/7", {"R": "4", "V": "2"}, 2, "sim", None), ("5/7", {"R": "2", "V": "2"}, 2, "sim", None)], ev=[], var=("cnt", "V"), ab=("21", "1428")))],
    "cond": [("تسيير  \n2017", dict(sub="t2", v={"p1": "0,35", "q1": "0,45", "q2": "0,6"})), ("تسيير  \n2018", dict(sub="t2", v={"p1": "70%", "q1": "50%", "pb": "40%"})),
             ("تسيير  \n2016", dict(sub="t3", v={"p1": "20%", "p2": "50%", "q1": "0,8", "q2": "0,6", "q3": "0,7"})), ("حادثتان  \nمستقلتان", dict(sub="ev", v={"A": "0,4", "U": "0,7"}, indep=True)), ("حادثتان", dict(sub="ev", v={"A": "1/2", "B": "1/3", "U": "3/4"}))],
    "law": [("علوم  \n2026", dict(x="1 2 3", p="1/10 a 2a")), ("رياضيات  \n2021", dict(x="1 2 3 4", p="1/3 1/6 1/4 1/4")), ("لعبة  \n2018", dict(x="100-a 50-a -a", p="1/7 4/7 2/7")), ("قيم  \nسالبة", dict(x="-2 -1 1 3", p="0,12 0,5 0,08 0,3", cond=(">", "0")))],
    "count": [("لجنة", dict(sub="c", n=7, p=2)), ("سحب  \n3 من 10", dict(sub="c", n=10, p=3)), ("$(x+2)^5$", dict(sub="b", a="x", b="2", m=5)), ("$(2x-3)^4$", dict(sub="b", a="2x", b="-3", m=4))],
}
GO = {"urn": "حل التمرين", "tree": "حل التمرين", "cond": "احسب", "law": "ادرس القانون", "count": "احسب"}
CSS = """<style>
.stApp div[class*="st-key-pb_"] input { direction: ltr; text-align: center; }
.stApp div[class*="st-key-pb_"] label p { font-size: 14.5px !important; }
.stApp div[class*="st-key-pb_g"] div[data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap: 8px !important; direction: rtl; margin-bottom: 0; }
.stApp div[class*="st-key-pb_g"] div[data-testid="stColumn"] { min-width: 0 !important; flex: 1 1 0 !important; }
.stApp div[class*="st-key-pb_g"] div[data-baseweb="select"] * { font-size: 14px; }
.stApp div[class*="st-key-pb_br"] { background: rgba(8,18,28,.45); border: 1px solid rgba(143,214,232,.25); border-radius: 14px; padding: 10px 12px 12px; gap: 6px !important; }
.stApp div[class*="st-key-pb_br"] [data-testid="stMarkdown"], .stApp div[class*="st-key-pb_br"] [data-testid="stMarkdownContainer"] { width: 100% !important; margin: 0 !important; }
.stApp div[class*="st-key-pb_xev"] { gap: 6px !important; }
.pb-br { direction: rtl; text-align: right; color: #F2C177; font: 800 17px/1.5 Tajawal, sans-serif; padding-bottom: 8px; }
.pb-br b { display: inline-block; direction: ltr; color: #8FD6E8; }
.stApp div[data-testid="stSelectbox"] [role="group"] { background: rgba(8,18,28,.6) !important; border: 1px solid rgba(143,214,232,.35) !important; border-radius: 12px !important; direction: rtl; }
.stApp div[data-testid="stSelectbox"] [role="group"] input { direction: rtl !important; text-align: right !important; font-size: 14.5px !important; padding: 0 12px 0 0 !important; text-overflow: ellipsis; cursor: pointer; }
[role="listbox"] [role="option"], [role="listbox"] [role="option"] * { direction: rtl !important; text-align: right !important; font-family: Tajawal, sans-serif !important; font-size: 15.5px; white-space: normal !important; }
.stApp div[data-testid="stMultiSelect"] [role="group"], .stApp div[data-testid="stMultiSelect"] div[data-baseweb="select"] > div { background: rgba(8,18,28,.6) !important; border: 1px solid rgba(143,214,232,.35) !important; border-radius: 12px; }
.stApp div[data-testid="stCheckbox"] label > div:not([data-testid]) { direction: ltr; }
.stApp div[class*="st-key-ls_ex_pb"] button p { direction: rtl; }
.stApp div[class*="st-key-pb_f_"] label p::before, .stApp div[class*="st-key-pb_b_"] label p::before { content: ''; display: inline-block; width: 13px; height: 13px; border-radius: 50%; margin-left: 6px; vertical-align: -1px; border: 1px solid rgba(255,255,255,.45); background: var(--ball, transparent); }
""" + "\n".join(f'.stApp div[class*="st-key-pb_f_{c}"], .stApp div[class*="st-key-pb_b_{c}"] {{ --ball: {v[1]}; }}' for c, v in W.COLOURS.items()) + """
</style>"""


def _select(label, options, **k):
    """a list without typing: no phone keyboard over the choices (older Streamlit: an ordinary list)"""
    try:
        return st.selectbox(label, options, filter_mode=None, **k)
    except TypeError:
        return st.selectbox(label, options, **k)


def plain(t):
    """text of an event without LaTeX, for a list"""
    t = re.sub(r"\\frac\{(\d+)\}\{(\d+)\}", r"\1/\2", t)
    return t.replace("$", "").replace("\\", "")


# ------------------------------------------------------------------ calculation -> plain data (cached)
def _abc(ab, cond):
    a, b = (W.value(t or d, "", False) for t, d in zip(ab, ("1", "0")))
    c = (OPT[cond[0]], W.value(cond[1], "", False)) if cond[1].strip() else None
    return (a, b), c


def _solve(mode, a):
    if mode == "urn":
        kind, numbered, fields, k, how, ev, var, pair, ab, cond, target, tree = a
        u = G.make_urn(kind, dict(fields), numbered)
        S = [s for L in G.specs(u, k, how if k > 1 else "sim").values() for s in L]
        V = G.variables(u, k, how if k > 1 else "sim")
        by = {plain(G.label(u, k, s, how if k > 1 else "sim")): s for s in S}
        ab, cond = _abc(ab, cond)
        ev = [by[t] for t in ev if t in by]
        r = G.analyse_urn(u, k, how, ev, next((s for s, t in V if t == var), None), pair, ab, cond, W.prob(target, "P(A)", True),
                          "no" if tree == NO else next((s for s, t in G.tree_options(u, k, how) if t == tree), None))
        words = lambda: T.urn(u, k, how, [G.event(u, k, s, how if k > 1 else "sim") for s in ev], var if any(t == var for _, t in V) else "", pair, ab, cond, W.prob(target, "P(A)", True), r)
    elif mode == "tree":
        kind, brs, ev, var, ab, cond, tree, *story = a
        story = story[0] if story else ()
        bs = _branches(kind, brs)
        S, U, K = G.tree_specs(bs)
        by = {plain(G.label(U, K, s)): s for s in S}
        ab, cond = _abc(ab, cond)
        ev = [by[t] for t in ev if t in by]
        r = G.analyse_tree(bs, ev, next((s for s, t in _tvars(kind, bs) if t == var), None), ab, cond, tree)
        words = lambda: T.branches(bs, ev, var if any(t == var for _, t in _tvars(kind, bs)) else "", ab, cond, r, tree, _typed(kind, brs, dict(story)) if story else None)
        if story:
            r = dict(r)
            r["free"] = [_story(bs, dict(story))] + list(r.get("free", []))
    elif mode == "cond":
        sub, v, indep, tree = a
        v = dict(v)
        P = lambda q, n: W.prob(v.get(q), n, True)
        if sub == "ev":
            g = {q: P(q, n) for q, n in (("A", "P(A)"), ("B", "P(B)"), ("I", r"P(A\cap B)"), ("U", r"P(A\cup B)"), ("AB", "P_A(B)"), ("BA", "P_B(A)"))}
            r = G.analyse_two(g, indep, tree)
            words = lambda: T.two(g, indep, r, tree)
        else:
            n = 2 if sub == "t2" else 3
            ps = [P(f"p{i + 1}", f"P(A_{i + 1})") for i in range(n)]
            qs, pb = [P(f"q{i + 1}", "P(B)") for i in range(n)], P("pb", "P(B)")
            r = G.analyse_cond(ps, qs, pb, tree)
            words = lambda: T.cond(ps, qs, pb, r, tree)
    elif mode == "law":
        ab, cond = _abc(a[2], a[3])
        r = G.analyse_law(a[0], a[1], ab, cond)
        words = lambda: T.law(ab, cond, r)
    elif a[0] == "c":
        r = G.analyse_count(a[1], a[2])
        words = lambda: T.count(a[1], a[2], r)
    else:
        r = G.analyse_binom(_poly(a[1], "a"), _poly(a[2], "b"), a[3])
        words = lambda: T.binom(r)
    out = {k: r.get(k, []) for k in ("free", "full", "lock")}
    try:
        out["stmt"] = words()        # the exercise in words, for the PDF: never a reason to lose the solution
    except Exception:
        out["stmt"] = None
    return out


def _typed(kind, brs, acts):
    """(U1, U2 or None, {colour: (what is done with the first ball, urn of the next draw)}): the urns as typed, before the first ball is moved"""
    u1, u2, do = {b[4]: b[0].split("/")[0] for b in brs}, None, {}
    for _p, f, _k, _h, c in brs:
        a = acts.get(c, "back1")
        put, then = ACT[a].split(" ثم نسحب من ")
        do[c] = (put, then)
        if a in ("to2", "out2"):
            u2 = {q: str(int(v) - (a == "to2" and q == c)) for q, v in f}
    urn = lambda f: G.make_urn(kind, f, False) if any(int(v) for v in f.values()) else None
    return urn(u1), urn(u2) if u2 else None, do


def _story(bs, acts):
    """first section when a first ball of U1 chose what follows: its probabilities, then the urn of each case"""
    its = [("text", "الكرية الأولى تُسحب من $U_1$، واحتمال كل لون هو عدد كرياته على عدد كريات $U_1$:"),
           ("math", r"\quad;\quad ".join(f"P({b.name})={W.sp.latex(b.p)}" for b in bs))]
    for b in bs:
        a = acts.get(b.first, "back1")
        its.append(("text", f"• إذا كانت {W.LABEL[b.first]} (${b.name}$): {ACT[a]}، وهو يحتوي حينئذ على {T.inside(b.u)[0]}."))
    return ("الكرية الأولى، ومحتوى الكيس بعدها", its)


def _poly(t, name):
    s = W.clean(t).replace(" ", "").replace(",", ".").replace("²", "^2").lower()
    if not s or not re.fullmatch(r"[\dx+\-*/^().]+", s) or len(s) > 24:
        raise Bad(f"اكتب ${name}$ بدلالة $x$ أو عددًا، مثل: 2x أو -3 أو 1/2.")
    s = re.sub(r"(?<=[\dx)])(?=[x(])", "*", s).replace("^", "**")
    if re.search(r"\*\*\D|\*\*\d\d", s):
        raise Bad("أس كبير أو غير مفهوم.")
    try:
        mathguard.check(s)
        v = W.sp.sympify(s, rational=True)
    except Exception:
        raise Bad(f"لم أفهم «{t}».")
    return v


def _branches(kind, brs):
    out = []
    for i, (p, f, k, how, first) in enumerate(brs):
        try:
            u = G.make_urn(kind, dict(f), False)
        except Bad as e:
            raise Bad(f"$U_{i + 1}$: " + str(e))
        if u.sym:
            raise Bad("هنا اكتب أعدادًا معلومة (دون $n$).")
        try:
            out.append(G.Branch(W.COLOURS[first][0] + "_1" if first and len({b[4] for b in brs}) == len(brs) else f"U_{i + 1}", W.prob(p, f"P(U_{i + 1})"), u, k, how, first))
        except Bad as e:
            raise Bad(f"$U_{i + 1}$: " + str(e))
    return out


def _tvars(kind, bs):
    return [(s, G.tree_var_text(kind, s)) for s in [("cnt", c) for c in G._all_cols(bs)] + ([("ncol",)] if len(G._all_cols(bs)) > 1 else [])]


@st.cache_data(show_spinner=False, max_entries=200)
def solve(mode, args):
    try:
        d = ui.run(_solve, (mode, args), 30)
    except Bad as e:
        return {"error": str(e)}
    except Exception:
        return {"error": "تعذّر الحساب لهذه المعطيات. راجعها من فضلك."}
    return d or {"error": "الحساب طويل جدًا لهذه المعطيات. قلّل عدد العناصر أو عدد السحبات."}


@st.cache_data(show_spinner=False, max_entries=60)
def _pdf(mode, args, fmt="pdf"):
    d = solve(mode, args)
    first = d["free"][:1] if mode == "tree" and len(args) > 7 and args[7] else []      # the first ball and the urn after it: read before the branches
    b = ui.run(lessonexport.make, (fmt, "الاحتمالات", d["stmt"], first + d["full"]), 40)
    if not b:
        raise RuntimeError("pdf")       # a failure is not kept in the cache
    return b


def pdf(mode, args, fmt="pdf"):
    try:
        return _pdf(mode, args, fmt)
    except Exception:
        return None


# ------------------------------------------------------------------ state of the fields
def _d(k, v):
    """first value of a widget, kept when the widget leaves the screen"""
    k = "pb_" + k
    st.session_state[k] = st.session_state.get(k, v)
    return k


def _set(**kw):
    for k, v in kw.items():
        st.session_state["pb_" + k] = v


def _load(mode, e):
    if mode == "urn":
        _set(kind=e["kind"], show=e["show"], k=e["k"], how=e["how"], target=e.get("target", ""), pair=e.get("pair", 0), tree=AUTO)     # the answer on the tree (wt) stays as the pupil left it
        for c in ALL + ["0"]:
            _set(**{"f_" + c: e["f"].get("" if c == "0" else c, "")})
        u = G.make_urn(e["kind"], e["f"], e["show"] != "c")
        S = G.specs(u, e["k"], e["how"])
        for i in range(3):
            s = e["ev"][i] if i < len(e["ev"]) else None
            _set(**{f"fam{i}": next((G.family(u)[f] for f, L in S.items() if s in L), NO), f"ev{i}": plain(G.label(u, e["k"], s, e["how"])) if s else NO})
        _set(var=next((t for s, t in G.variables(u, e["k"], e["how"]) if s == e["var"]), NO))
    elif mode == "tree":
        _set(tkind=e["kind"], cols=e["cols"], nb=len(e["br"]), first=bool(e.get("first")), tsel="first" if e.get("rules") else "p")
        for i, f in enumerate(e.get("u", ())):                   # the Bac text as it is: U1, U2 and what is done with the first ball
            _set(**{f"fb_{q}{i}": v for q, v in f.items()})
        for c, (a, k, how) in e.get("rules", {}).items():
            _set(**{f"fa{c}": a, f"fk{c}": k, f"fh{c}": how})
        for i, (p, f, k, how, first) in enumerate(e["br"]):
            _set(**{f"bp{i}": p, f"bk{i}": k, f"bh{i}": how, f"bf{i}": first or e["cols"][0]})
            for c in ALL:
                _set(**{f"b_{c}{i}": f.get(c, "")})
        S, U, K = G.tree_specs(_branches(e["kind"], e["br"]))
        for i in range(2):
            _set(**{f"tev{i}": plain(G.label(U, K, e["ev"][i])) if i < len(e["ev"]) else NO})
        _set(tvar=G.tree_var_text(e["kind"], e["var"]) if e["var"] else NO)
    elif mode == "cond":
        _set(sub=e["sub"], indep=bool(e.get("indep")))
        for q in ("p1", "p2", "p3", "q1", "q2", "q3", "pb", "A", "B", "I", "U", "AB", "BA"):
            _set(**{"c_" + q: e["v"].get(q, "")})
    elif mode == "law":
        _set(x=e["x"], p=e["p"])
    else:
        _set(csub=e["sub"])
        _set(**({"n": e["n"], "pp": e["p"]} if e["sub"] == "c" else {"a": e["a"], "b": e["b"], "m": e["m"]}))
    if mode in ("urn", "tree", "law"):
        a, b = e.get("ab", ("", ""))
        o, v = e.get("cond", (">", ""))
        _set(**{f"ea_{mode}": a, f"eb_{mode}": b, f"op_{mode}": o, f"cv_{mode}": v})


def _pick(label, options, key, default, **k):
    """selectbox whose list depends on the data: a choice that no longer exists goes back to the default"""
    key = _d(key, default)
    if st.session_state[key] not in options:
        st.session_state[key] = default if default in options else options[0]
    return _select(label, options, key=key, **k)


def _extras(mode):
    with st.expander("إضافات: $E(aX+b)$ و $P(X>c)$"):
        with st.container(key=f"pb_gx{mode}"):
            c = st.columns(4)
        a = c[0].text_input("a", key=_d(f"ea_{mode}", ""), placeholder="1")
        b = c[1].text_input("b", key=_d(f"eb_{mode}", ""), placeholder="0")
        with c[2]:
            o = _select("الشرط", list(OPS), key=_d(f"op_{mode}", ">"), format_func=OPS.get)
        v = c[3].text_input("c", key=_d(f"cv_{mode}", ""), placeholder="…")
    return (a.strip(), b.strip()), (o, v.strip())


def _ask_tree(n):
    """the tree is drawn only when the pupil wants it"""
    st.markdown(f"<div class='ls-step'>{n} هل تريد استعمال شجرة الاحتمالات؟</div>", unsafe_allow_html=True)
    with st.container(key="ls_mode_k_pbwt"):
        return st.radio("شجرة الاحتمالات", [True, False], horizontal=True, label_visibility="collapsed", format_func={True: "نعم", False: "لا"}.get, key=_d("wt", False))


# ------------------------------------------------------------------ the five forms -> arguments of solve()
def _form_urn():
    with st.container(key="pb_g1"):
        c1, c2 = st.columns(2)
    with c1:
        kind = _select("العناصر", list(KIND), key=_d("kind", "ball"), format_func=KIND.get)
    if kind in ("ball", "card"):
        with c2:
            show = _select("تتميز بـ", list(SHOW), key=_d("show", "c"), format_func=SHOW.get)
    else:
        show = "c"
    num = show != "c"
    tip = "اكتب **الأرقام** وبينها فراغ: $0\\ \\ 1\\ \\ 1\\ \\ 3$. وإذا تكرّر الرقم 2 أربع مرات فاكتب $2{\\times}4$." if num else "اكتب **عدد** العناصر من كل صنف، واترك الباقي فارغًا. العدد المجهول يُكتب n أو n+2."
    if kind in W.PEOPLE:
        tip = "اكتب عدد " + ("الرجال وعدد النساء" if kind == "people" else "التلاميذ وعدد التلميذات") + " في المجموعة كلها. العدد المجهول يُكتب n أو n+2."
    ui.items([("text", tip)])
    f = {}
    if show == "n":
        f[""] = st.text_input("الأرقام كلها", key=_d("f_0", ""), placeholder="1 1 2 2 2 3")
    else:
        g = list(W.KINDS[kind][2])
        for i in range(0, len(g), 2):
            with st.container(key=f"pb_gf{i}"):
                for c, col in zip(g[i:i + 2], st.columns(2)):
                    f[c] = col.text_input(W.LABEL[c], key=_d("f_" + c, ""), placeholder="1 2 2" if num else "0")
    ppl = kind in W.PEOPLE
    st.markdown(f"<div class='ls-step'>③ {'اللجنة' if ppl else 'السحب'}</div>", unsafe_allow_html=True)
    k = st.number_input("عدد أعضاء اللجنة" if ppl else "عدد العناصر المسحوبة", 1, 5, step=1, key=_d("k", 2))
    how = "sim"
    if k > 1:
        with st.container(key="ls_mode_k_pbhow" if ppl else "ls_mode_pbhow"):
            H = HOWP if ppl else HOW
            if st.session_state[_d("how", "sim")] not in H:
                st.session_state["pb_how"] = "sim"
            how = st.radio("نوع اللجنة" if ppl else "كيفية السحب", list(H), horizontal=True, label_visibility="collapsed", format_func=H.get, key="pb_how")
    try:
        u = G.make_urn(kind, f, num)
        G.Draw(u, k, how)
        S = G.specs(u, k, how)
    except Bad as e:
        return None, str(e)
    st.markdown("<div class='ls-step'>④ الحوادث والمتغير العشوائي</div>", unsafe_allow_html=True)
    fams = {G.family(u)[q]: [plain(G.label(u, k, s, how)) for s in L] for q, L in S.items() if L}
    ev = []
    for i in range(1 if u.sym else 3):
        with st.container(key=f"pb_xev{i}"):
            fam = _pick(f"الحادثة {'ABC'[i]}", [NO] + list(fams), f"fam{i}", NO)
            if fam != NO:
                ev.append(_pick(f"نص الحادثة {'ABC'[i]}", fams[fam], f"ev{i}", fams[fam][0], label_visibility="collapsed"))
    target = st.text_input("قيمة P(A) المعطاة لتعيين n", key=_d("target", ""), placeholder="1/5") if u.sym else ""
    pair = None
    if len(ev) == 3:
        with st.container(key="ls_mode_pbpair"):
            q = st.radio("الحادثتان", [0, 1, 2], horizontal=True, label_visibility="collapsed", format_func=["$A\\cap B$", "$A\\cap C$", "$B\\cap C$"].__getitem__, key=_d("pair", 0))
        pair = [(0, 1), (0, 2), (1, 2)][q]
    var = _pick("المتغير العشوائي X", [NO] + [t for _, t in G.variables(u, k, how)], "var", NO)
    ab, cond = _extras("urn") if var != NO and not u.sym else (("", ""), (">", ""))
    T = [t for _, t in G.tree_options(u, k, how)]
    tree = NO
    if T and _ask_tree("⑤"):
        tree = _pick("ماذا نكتب على الفروع؟", [AUTO] + T, "tree", AUTO)
    return (kind, num, tuple(f.items()), k, how, tuple(ev), var, pair, ab, cond, target, tree), None


ACT = {"back1": "نعيدها إلى $U_1$ ثم نسحب من $U_1$", "to2": "نضعها في $U_2$ ثم نسحب من $U_2$",
       "out1": "نضعها جانبًا ثم نسحب من $U_1$", "out2": "نضعها جانبًا ثم نسحب من $U_2$"}
SEL = {"p": "الكيس يُختار  \nباحتمال معطى", "first": "كرية أولى من $U_1$  \nتحدّد ما بعدها"}


def _count(t, name):
    t = str(t or "").strip() or "0"
    if not re.fullmatch(r"\d{1,3}", t):
        raise Bad(f"{name}: اكتب عددًا طبيعيًا.")
    return int(t)


def first_branches(c1, c2, rules):
    """Bac 2025: a first ball from U1; its colour says where it goes and from which urn the next balls come (teacher 2026-12-21).
    c1, c2 = {colour: count}; rules = {colour: (action, k, how)} -> brs of the tree (probability = count / total, contents after the move)"""
    n1 = sum(c1.values())
    if n1 == 0:
        raise Bad("اكتب محتوى الكيس $U_1$.")
    brs = []
    for c, m in c1.items():
        if not m or c not in rules:
            continue
        act, k, how = rules[c]
        u = dict(c1 if act in ("back1", "out1") else c2)
        if act == "to2":
            u[c] = u.get(c, 0) + 1
        elif act == "out1":
            u[c] -= 1
        if sum(u.values()) < k:
            raise Bad(f"إذا كانت الكرية الأولى {W.LABEL[c]}: لا يحتوي الكيس على {k} كريات.")
        brs.append((f"{m}/{n1}", tuple((q, str(v)) for q, v in u.items()), k, how, c))
    if len(brs) < 2:
        raise Bad("نحتاج لونين على الأقل في $U_1$.")
    return tuple(brs)


def _form_first(kind):
    g = list(W.KINDS[kind][2])
    if len(g) > 2:
        cols = st.multiselect("الألوان الموجودة", g, key=_d("cols", ["R", "V"]), format_func=W.LABEL.get, max_selections=4)
        g = [c for c in g if c in cols]
    if len(g) < 2:
        return None, "اختر لونين على الأقل."
    cs = []
    for i in range(2):
        with st.container(key=f"pb_br{i}"):
            st.markdown(f"<div class='pb-br'>محتوى الكيس {('الأول', 'الثاني')[i]} <b>U{i + 1}</b></div>", unsafe_allow_html=True)
            f = {}
            for j in range(0, len(g), 2 if len(g) in (2, 4) else 3):
                z = g[j:j + (2 if len(g) in (2, 4) else 3)]
                with st.container(key=f"pb_gc{i}{j}"):
                    for q, col in zip(z, st.columns(len(z))):
                        f[q] = col.text_input(W.LABEL[q], key=_d(f"fb_{q}{i}", ""), placeholder="0")
            cs.append(f)
    try:
        c1 = {q: _count(v, "$U_1$") for q, v in cs[0].items()}
        c2 = {q: _count(v, "$U_2$") for q, v in cs[1].items()}
    except Bad as e:
        return None, str(e)
    rules = {}
    for c in g:
        if not c1.get(c):
            continue
        with st.container(key=f"pb_br_r{c}"):
            st.markdown(f"<div class='pb-br'>إذا كانت الكرية الأولى {W.LABEL[c]}</div>", unsafe_allow_html=True)
            act = _select("ماذا نفعل بها؟", list(ACT), key=_d(f"fa{c}", "back1" if c == g[0] else "to2"), format_func=lambda a: ACT[a].replace("$", ""))
            with st.container(key=f"pb_gr{c}"):
                a, b = st.columns(2)
            k = a.number_input("عدد الكريات المسحوبة بعدها", 1, 4, step=1, key=_d(f"fk{c}", 2))
            with b:
                how = _select("كيفية السحب", list(HOW1), key=_d(f"fh{c}", "sim"), format_func=HOW1.get) if k > 1 else "sim"
        rules[c] = (act, k, how)
    try:
        brs = first_branches(c1, c2, rules)
    except Bad as e:
        return None, str(e)
    return brs, None


def _form_tree():
    with st.container(key="ls_mode_k_pbsel"):
        sel = st.radio("اختيار الكيس", list(SEL), horizontal=True, label_visibility="collapsed", format_func=SEL.get, key=_d("tsel", "p"))
    if sel == "first":
        kind = "ball"
        brs, err = _form_first(kind)
        if err:
            return None, err
        return _tree_tail(kind, brs, tuple((b[4], st.session_state.get(f"pb_fa{b[4]}", "back1")) for b in brs))
    with st.container(key="pb_g2"):
        c1, c2 = st.columns(2)
    with c1:
        kind = _select("العناصر", list(TKIND), key=_d("tkind", "ball"), format_func=TKIND.get)
    with c2:
        nb = _select("عدد المجموعات" if kind == "people" else "عدد الأكياس", [2, 3], key=_d("nb", 2))
    g = list(W.KINDS[kind][2])
    if len(g) > 2:
        cols = st.multiselect("الألوان الموجودة", g, key=_d("cols", ["R", "V"]), format_func=W.LABEL.get, max_selections=4)
        g = [c for c in g if c in cols]
    ppl = kind in W.PEOPLE
    first = st.toggle("المجموعة تتعلّق بجنس الفرد الأول، ويُحسب ضمن اللجنة" if ppl else "المحتوى يتعلّق بلون الكرية الأولى، وتُحسب مع المسحوبة", key=_d("first", False))
    if len(g) < 2:
        return None, "اختر لونين على الأقل."
    brs = []
    for i in range(nb):
        with st.container(key=f"pb_br{i}"):
            st.markdown(f"<div class='pb-br'>{'المجموعة' if kind == 'people' else 'الكيس'} {('الأولى', 'الثانية', 'الثالثة')[i] if kind == 'people' else ('الأول', 'الثاني', 'الثالث')[i]} <b>U{i + 1}</b></div>", unsafe_allow_html=True)
            with st.container(key=f"pb_gb{i}"):
                c = st.columns(2)
            p = c[0].text_input("احتمال اختياره" if kind != "people" else "احتمال اختيارها", key=_d(f"bp{i}", "1/2" if nb == 2 else "1/3"))
            k = c[1].number_input("عدد الباقين" if ppl and first else "عدد أعضاء اللجنة" if ppl else "عدد المسحوبة", 1, 4, step=1, key=_d(f"bk{i}", 2))
            f = {}
            for j in range(0, len(g), 2 if len(g) in (2, 4) else 3):
                z = g[j:j + (2 if len(g) in (2, 4) else 3)]
                with st.container(key=f"pb_gc{i}{j}"):
                    for q, col in zip(z, st.columns(len(z))):
                        f[q] = col.text_input(W.LABEL[q], key=_d(f"b_{q}{i}", ""), placeholder="0")
            H = {"sim": HOWP1["sim"]} if ppl and first else HOWP1 if ppl else HOW1
            how = _pick("نوع اللجنة" if ppl else "كيفية السحب", list(H), f"bh{i}", "sim", format_func=H.get) if k > 1 else "sim"
            fr = _pick("الفرد الأول" if ppl else "لون الكرية الأولى", g, f"bf{i}", g[min(i, len(g) - 1)], format_func=W.LABEL.get) if first else None
        brs.append((p, tuple(f.items()), k, how, fr))
    return _tree_tail(kind, tuple(brs))


def _tree_tail(kind, brs, story=()):
    """events and X of a tree; story = ((colour, action), …) when a first ball of U1 chose the urn"""
    try:
        bs = _branches(kind, brs)
        S, U, K = G.tree_specs(bs)
    except Bad as e:
        return None, str(e)
    st.markdown("<div class='ls-step'>③ الحوادث والمتغير العشوائي</div>", unsafe_allow_html=True)
    L = [plain(G.label(U, K, s)) for s in S]
    ev = [t for t in (_pick(f"الحادثة {'EF'[i]}", [NO] + L, f"tev{i}", NO) for i in range(2)) if t != NO]
    var = _pick("المتغير العشوائي X", [NO] + [t for _, t in _tvars(kind, bs)], "tvar", NO)
    ab, cond = _extras("tree") if var != NO else (("", ""), (">", ""))
    return (kind, tuple(brs), tuple(ev), var, ab, cond, _ask_tree("④"), story), None


SUB = {"t2": "حادثة وعكسها  \n$A$، $\\overline{A}$", "t3": "3 حوادث  \n$A_1$، $A_2$، $A_3$", "ev": "حادثتان  \n$A\\cup B$، $A\\cap B$"}


def _form_cond():
    with st.container(key="ls_mode_pbsub"):
        sub = st.radio("المعطيات", list(SUB), horizontal=True, label_visibility="collapsed", format_func=SUB.get, key=_d("sub", "t2"))
    T = lambda col, q, lab: col.text_input(lab, key=_d("c_" + q, ""), placeholder="؟")
    ui.items([("text", "اكتب ما أُعطي فقط (2/5 أو 0,4 أو 40%) واترك المجهول فارغًا.")])
    v, indep = {}, False
    if sub == "ev":
        for n, row in enumerate(((("A", "$P(A)$"), ("B", "$P(B)$")), (("I", r"$P(A\cap B)$"), ("U", r"$P(A\cup B)$")), (("AB", "$P_A(B)$"), ("BA", "$P_B(A)$")))):
            with st.container(key=f"pb_ge{n}"):
                for (q, lab), col in zip(row, st.columns(2)):
                    v[q] = T(col, q, lab)
        indep = st.toggle("الحادثتان $A$ و $B$ مستقلتان", key=_d("indep", False))
    else:
        n = 2 if sub == "t2" else 3
        nm = ["A", r"\overline{A}"] if n == 2 else ["A_1", "A_2", "A_3"]
        for i in range(n):
            with st.container(key=f"pb_ge{i}"):
                c1, c2 = st.columns(2)
            v[f"p{i + 1}"] = T(c1, f"p{i + 1}", f"$P({nm[i]})$")
            v[f"q{i + 1}"] = T(c2, f"q{i + 1}", f"$P_{{{nm[i]}}}(B)$")
        v["pb"] = T(st, "pb", "$P(B)$ إن أُعطي")
    return (sub, tuple(v.items()), indep, _ask_tree("③")), None


def _form_law():
    ui.items([("text", "افصل بين القيم بفراغ. العدد المجهول $\\alpha$ يُكتب $a$، مثل: $1/10\\ \\ a\\ \\ 2a$")])
    x = st.text_input("قيم المتغير $x_i$", key=_d("x", ""))
    p = st.text_input("الاحتمالات $P(X=x_i)$ بالترتيب نفسه", key=_d("p", ""))
    ab, cond = _extras("law")
    return (x, p, ab, cond), None


def _form_count():
    with st.container(key="ls_mode_k_pbcsub"):
        sub = st.radio("النوع", ["c", "b"], horizontal=True, label_visibility="collapsed", format_func={"c": "عدد الإمكانيات  \nقوائم، ترتيبات، توفيقات", "b": "دستور ثنائي الحد  \n$(a+b)^n$"}.get, key=_d("csub", "c"))
    with st.container(key="pb_gn"):
        if sub == "c":
            c1, c2 = st.columns(2)
            return ("c", c1.number_input("عدد العناصر كلها n", 1, 60, step=1, key=_d("n", 10)), c2.number_input("عدد العناصر المختارة p", 1, 12, step=1, key=_d("pp", 3))), None
        c1, c2, c3 = st.columns(3)
        return ("b", c1.text_input("a", key=_d("a", "x")), c2.text_input("b", key=_d("b", "2")), c3.number_input("الأس n", 2, 8, step=1, key=_d("m", 5))), None


def _same(mode, a):
    """the exercise without its questions: another event, another X or the tree on the same urns is not another exercise"""
    if mode == "urn":
        return a[0], a[2], a[3], a[4]
    if mode == "tree":
        return a[0], a[1], a[7]
    return a[:3] if mode == "cond" else a[:2] if mode == "law" else a


def page():
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(f"<div class='ls-hero'>{icons.img('proba', 84)}<b>الاحتمالات</b>سحب من كيس أو عدة أكياس، اختيار لجنة، شجرة الاحتمالات، الاحتمال الشرطي، قانون المتغير العشوائي، والعدّ</div>"
                "<div class='ls-step'>① ما نوع التمرين؟</div>", unsafe_allow_html=True)
    with st.container(key="ls_mode5_proba"):
        mode = st.radio("نوع التمرين", list(MODES), horizontal=True, label_visibility="collapsed", format_func=MODES.get, key=_d("mode", "urn"))
    if mode in ("tree", "cond"):
        st.markdown("<div class='ls-tag'>الاحتمال الشرطي والشجرة: علوم تجريبية، رياضيات، تسيير واقتصاد</div>", unsafe_allow_html=True)
    if not st.session_state.get("pb_in_" + mode):
        st.session_state["pb_in_" + mode] = True
        _load(mode, EX[mode][0][1])
    st.markdown("<div class='ls-step'>② اكتب المعطيات، أو اختر مثالًا</div>", unsafe_allow_html=True)
    n = 3 if len(EX[mode]) in (5, 6) else 4
    for i in range(0, len(EX[mode]), n):
        with st.container(key=f"ls_ex_pb_{mode}{i}"):
            for j, (col, e) in enumerate(zip(st.columns(n), EX[mode][i:i + n])):
                if col.button(e[0], key=f"pb_ex_{mode}_{i + j}", width="stretch"):
                    _load(mode, e[1])
    args, err = {"urn": _form_urn, "tree": _form_tree, "cond": _form_cond, "law": _form_law, "count": _form_count}[mode]()
    go = st.button(GO[mode], key="pb_go", type="primary", width="stretch")
    if go:
        st.session_state.pb_runs = st.session_state.get("pb_runs", 0) + 1
    if not err:
        with st.spinner("⏳ أحسب…"):
            d = solve(mode, args)
        err = d.get("error")
    if err:
        with st.container(key="ls_err"):
            st.warning("⚠️ " + err)
        if go:
            ui.scroll_to("ls_err", st.session_state.pb_runs)
        return
    ex = ("proba", mode, _same(mode, args))
    full = ui.open_for(*ex)
    ui.result_title()
    if go:
        ui.scroll_to("ls_res", st.session_state.pb_runs)
    ui.sections(d["free"], 1, "f")
    if not full:
        ui.sections(d["lock"], len(d["free"]) + 1, "l")
        ui.locked("الحل الكامل خطوة بخطوة", "الرسم مجانًا", d["full"], *ex)
        return
    ui.opened(*ex)
    ui.sections(d["full"], len(d["free"]) + 1, "s")
    if d["stmt"]:
        ui.pdf_button((mode, args), lambda fmt: pdf(mode, args, fmt), "tamrin_ihtimalat.pdf")
