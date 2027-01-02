# -*- coding: utf-8 -*-
"""Probability page: the exercise written in words from what the pupil typed, as in a Bac subject.
statement -> {"text": items (data and drawing), "q": [(question, [sub-questions], sections of the solution it covers)], "pre": sections read before the answers}"""
import proba_engine as G
from proba_words import COLOURS, KINDS, NOUN_GROUPS, PEOPLE, committee, group, noun, num

PLACE = {"part": ("صندوق", "الصندوق")}
HOWQ = {"sim": ("وفي آن واحد", ""), "seq": ("", " على التوالي ودون إرجاع"), "rep": ("", " على التوالي ومع الإرجاع")}


def _join(L, last=" و"):
    """«a، b و c»; before a formula «و» keeps its space"""
    L = list(L)
    return L[0] if len(L) == 1 else "، ".join(L[:-1]) + last + ("" if not L[-1].startswith("$") else " ") + L[-1]


def _people(u):
    return u.kind in PEOPLE


def _numbers(L, fem=True):
    """«تحملان الرقمين 1 و 2» after a group of len(L) balls (L sorted, with repetitions)"""
    s = [f"${num(m)}$" for m in L]
    if len(L) == 1:
        return f"تحمل الرقم {s[0]}"
    if len(set(L)) == 1:
        return f"تحملان الرقم {s[0]}" if len(L) == 2 else f"تحمل كل منها الرقم {s[0]}"
    return f"تحملان الرقمين {s[0]} و {s[1]}" if len(L) == 2 else "تحمل الأرقام: " + "، ".join(s)


def inside(u):
    """-> (what the urn holds, [one line for each colour] or []) ; genitive: after «على» or «من»"""
    k = u.kind
    if u.cols and not u.nums:
        L = [group(k, c, u.n([a for a in u.atoms if a[0] == c])) + (G.one_only(k, c) if u.n([a for a in u.atoms if a[0] == c]) == 1 else "") for c in u.cols]
        if len(L) == 1:
            return L[0], []
        return ("" if u.sym else noun(k, u.total) + ": ") + _join(L), []
    if not u.cols:
        L = [m for m in u.nums for _ in range(u.atoms[None, m])]
        if len(u.nums) == len(L) or len(L) < 3:
            return f"{noun(k, len(L))} {_numbers(L)}", []
        return f"{noun(k, len(L))}: " + _join([f"{noun(k, u.atoms[None, m])}{G.one_only(k) if u.atoms[None, m] == 1 else ''} {_numbers([m] * u.atoms[None, m])}" for m in u.nums], "، و"), []
    out = []
    for c in u.cols:
        L = [m for m in u.nums for _ in range(u.atoms.get((c, m), 0))]
        out.append(f"{group(k, c, len(L))}{G.one_only(k) if len(L) == 1 else ''} {_numbers(L)}")
    return (noun(k, u.total), out) if len(out) > 1 else (out[0], [])


def holds(u, who=None):
    """«يحتوي كيس على 9 كريات …»"""
    t, L = inside(u)
    if _people(u):
        return f"{who or 'مجموعة'} تتكوّن من {t}" + (":" if L else "."), L
    same = " متماثلة لا نفرّق بينها عند اللمس"
    pl = PLACE.get(u.kind, ("كيس", "الكيس"))[0]
    head = "" if u.sym else noun(u.kind, u.total)
    if not who and head and t.startswith(head) and not (len(u.cols) == 1 and not u.nums) and u.total > 2:
        t = head + same + t[len(head):]
    return (f"{who} يحتوي على {t}" if who else f"يحتوي {pl} على {t}") + (":" if L else "."), L


def draws(u, k, how, where=None):
    """«نسحب عشوائيًا وفي آن واحد 3 كريات من الكيس» ; people: «نختار عشوائيًا من هذه المجموعة لجنة من 3 أفراد»"""
    if _people(u):
        return committee(u.kind, k, how, " من هذه المجموعة" if where is None else where)
    if k == 1:
        how = "sim"
    a, b = HOWQ[how] if k > 1 else ("", "")
    one = G.one_only(u.kind) if k == 1 else ""
    verb = "نسحب"
    place = where if where is not None else " من " + PLACE.get(u.kind, ("", "الكيس"))[1]
    if place.startswith(" منه"):
        verb, place = verb + place, ""
    return f"{verb} عشوائيًا {a + ' ' if a else ''}{(noun(u.kind, k) + ('ًا واحدًا' if one == ' واحد' else one)) if k == 1 else noun(u.kind, k)}{place}{b}"


def _events(E, names):
    return [f"${n}$: «{G._got(e.text)}»." for n, e in zip(names, E)]


def _moments(text, each, ab, cond, sections):
    """the question on X"""
    subs = ["عيّن قيم المتغير العشوائي $X$، ثم عرّف قانون احتماله."] if sections > 1 else []
    subs.append(r"احسب الأمل الرياضياتي $E(X)$ والتباين $V(X)$ والانحراف المعياري $\sigma(X)$.")
    if ab and (ab[0] != 1 or ab[1] != 0):
        a, b = ab
        subs.append("استنتج $E(" + f"{'' if a == 1 else '-' if a == -1 else num(a)}X" + (f"+{num(b)}" if b > 0 else num(b) if b < 0 else "") + ")$.")
    if cond:
        subs.append(f"احسب $P(X{cond[0]} {num(cond[1])})$.")
    return (f"ليكن $X$ المتغير العشوائي الذي يرفق بكل {each} {text}.", subs, sections)


def urn(u, k, how, E=(), X="", pair=None, ab=None, cond=None, target=None, r=None):
    t, L = holds(u)
    its = [("text", t)] + [("text", "• " + s + ("؛" if i < len(L) - 1 else ".")) for i, s in enumerate(L)]
    if u.sym:
        n0 = max([0] + [-int(v.subs(G.N, 0)) for v in map(G.sp.sympify, u.atoms.values()) if v.has(G.N)])
        its[0] = ("text", t[:-1] + (rf"، حيث $n$ عدد طبيعي و $n>{n0}$." if n0 else "، حيث $n$ عدد طبيعي غير معدوم."))
    its += [("svg", G.picture(u, k=k, how=how))] + [("text", draws(u, k, how) + ".")]
    q = []
    if r and r.get("tree"):
        q.append(("أنشئ شجرة الاحتمالات الموافقة لهذه التجربة.", [], 1))
    q.append((("احسب عدد اللجان الممكنة" if _people(u) and k > 1 else "احسب عدد الحالات الممكنة") + (" بدلالة $n$." if u.sym else "."), [], 1))
    by = " بدلالة $n$" if u.sym else ""
    if len(E) == 1:
        q.append((f"احسب{by} احتمال الحادثة {_events(E, 'A')[0]}", [], 1))
    elif E:
        q.append((f"احسب{by} احتمال كل حادثة من الحادثتين:" if len(E) == 2 else f"احسب{by} احتمال كل حادثة من الحوادث التالية:", _events(E, "ABC"), len(E)))
    if u.sym and target is not None and E:
        q.append((f"عيّن قيمة العدد الطبيعي $n$ حتى يكون $P(A)={num(target)}$.", [], 1))
    elif not u.sym and len(E) > 1:
        i, j = pair or (0, 1)
        a, b = "ABC"[i], "ABC"[j]
        pa, pb = r["P"][i], r["P"][j]
        c = [f"$P_{{{x}}}({y})$" for x, y, p in ((a, b, pa), (b, a, pb)) if p]
        q.append((f"العلاقة بين الحادثتين ${a}$ و ${b}$:", [rf"احسب $P({a}\cap {b})$ ثم $P({a}\cup {b})$."] + (["احسب " + (f"الاحتمالين الشرطيين {c[0]} و {c[1]}." if len(c) > 1 else f"الاحتمال الشرطي {c[0]}.")] if c else [])
                  + [f"هل الحادثتان ${a}$ و ${b}$ مستقلتان؟ علّل."], 2))
    if X:
        m = _moments(X + (" فيها" if _people(u) and k > 1 else ""), ("لجنة" if k > 1 else "اختيار") if _people(u) else "سحب", ab, cond, 3)
        if u.sym:
            m = (m[0], ["عرّف قانون احتمال المتغير العشوائي $X$ بدلالة $n$.", "احسب الأمل الرياضياتي $E(X)$ بدلالة $n$."], 3)
        q.append(m)
    return {"text": its, "q": q, "pre": []}


ORD3 = ["الأول", "الثاني", "الثالث"]


def _first_story(bs, story):
    """a first ball of U1 decides: the two urns as they were typed, then what is done for each colour (teacher 2026-12-31: the text of the PDF
    gave the urns after the move, so its numbers were not those of the page). story = (U1, U2 or None, {colour: what is done})"""
    u1, u2, acts = story
    its = [("text", f"• {holds(u, f'الكيس $U_{i}$')[0]}") for i, u in ((1, u1), (2, u2)) if u]
    its.append(("svg2", [G.picture(u, title=f"U{i}") for i, u in ((1, u1), (2, u2)) if u]))
    its.append(("text", "كل الكريات متماثلة لا نفرّق بينها عند اللمس. نسحب عشوائيًا كرية أولى من $U_1$:"))
    for b in bs:
        put, urn_ = acts[b.first]
        its.append(("text", f"• إذا كانت {COLOURS[b.first][2][0]} (الحادثة ${b.name}$): {put}، ثم {draws(b.u, b.k, b.how, f' من {urn_}')}."))
    its.append(("text", "نهتم بكل الكريات المسحوبة، بما فيها الأولى."))
    return its


def branches(bs, evs=(), X="", ab=None, cond=None, r=None, tree=True, story=None):
    u0, first = bs[0].u, bs[0].first
    ppl = _people(u0)
    nm = [f"${b.name}$" for b in bs]
    if story:
        its = _first_story(bs, story)
    elif first:
        its = [("text", f"{'نختار عشوائيًا' if ppl else 'نسحب عشوائيًا'} {KINDS[u0.kind][0][3] if ppl else noun(u0.kind, 1)} {'أول' if ppl else 'أولى'}:")]
        for i, b in enumerate(bs):
            w = COLOURS[b.first][2][0]
            its.append(("text", f"• {nm[i]}: «{('التلميذ الأول' if u0.kind == 'pupils' else 'الفرد الأول') if ppl else 'القطعة الأولى' if u0.kind == 'part' else 'الكرية الأولى'} {w}»، واحتمالها ${num(b.p)}$. عندئذ {G._then(b) if ppl else draws(b.u, b.k, b.how, '')} من {'مجموعة تتكوّن من' if ppl else PLACE.get(b.u.kind, ('كيس', ''))[0] + ' يحتوي على'} {inside(b.u)[0]}."))
        its.append(("text", "اللجنة هي كل الأفراد المختارين، بما فيهم الأول." if ppl else "نهتم بكل العناصر المسحوبة، بما فيها الأولى."))
    else:
        two = len(bs) == 2
        box = ("إحدى المجموعتين" if two else "إحدى المجموعات") if ppl else {"صندوق": "أحد الصندوقين" if two else "أحد الصناديق"}.get(PLACE.get(u0.kind, ("",))[0], "أحد الكيسين" if two else "أحد الأكياس")
        eq = len({b.p for b in bs}) == 1
        its = [("text", f"نختار عشوائيًا {box} {_join(nm)}" + ("، ولها نفس الاحتمال" if eq and not two else "، ولهما نفس الاحتمال" if eq else "، حيث " + _join([f"احتمال اختيار {n} هو ${num(b.p)}$" for n, b in zip(nm, bs)])) + ".")]
        for n, b in zip(nm, bs):
            its.append(("text", f"• {holds(b.u, n)[0][:-1]}، و{draws(b.u, b.k, b.how, ' منها' if ppl else ' منه')}."))
    if not story:
        its.append(("svg2", G.pictures(bs)))
    O, _ = G.outcomes(bs)
    live = [o for o in O if any(b.d.count([t for t, c in G._comps(b.d, G._col) if o[2](c)]) for b in bs)]
    what = "الاختيار" if ppl else "السحب"
    sign = f"نرمز لنتائج {what}{' الثاني' if first else ''} كما يلي:"
    given = [f"احسب الاحتمالات الشرطية علمًا أن ${b.name}$ محققة: " + _join([f"$P_{{{b.name}}}({o[0]})$" for o in live if b.d.count([t for t, c in G._comps(b.d, G._col) if o[2](c)])]) + "." for b in bs]
    q = [(f"أنشئ شجرة الاحتمالات الموافقة، وعلّل الاحتمالات المكتوبة على فروعها. {sign}" if tree else sign,
          [f"${o[0]}$: «{'اختيار' if ppl else 'الحصول على'} {o[1]}»." for o in live] + ([] if tree else given), len(bs) + (2 if story else 1)),
         ("احسب احتمال كل نتيجة: " + _join([f"$P({o[0]})$" for o in live]) + ".", [], 1),
         ("احسب الاحتمالات الشرطية: " + _join([f"$P_{{{o[0]}}}({b.name})$" for o in live for b in (bs[:1] if len(bs) == 2 else bs)]) + ".", [], 1)]
    if evs:
        used = {b.name for b in bs} | {o[0] for o in O}
        names = [x for x in "EFGHMT" if x not in used][:len(evs)]
        S, U, K = G.tree_specs(bs)
        E = [G.event(U, K, s) for s in evs]
        c = [f"$P_{{{n}}}({bs[0].name})$" for n, p in zip(names, r["EV"]) if p]
        then = f"، ثم {_join(c)}" if c else ""
        if len(E) == 1:
            q.append((f"احسب احتمال الحادثة {_events(E, names)[0]}" + (f" ثم احسب {c[0]}." if c else ""), [], 1))
        else:
            q.append((f"احسب احتمال كل حادثة من الحادثتين التاليتين{then}:", _events(E, names), len(E)))
    if X:
        q.append(_moments(X + (" فيها" if ppl else ""), "لجنة" if ppl else "تجربة", ab, cond, 3))
    return {"text": its, "q": q, "pre": []}


def cond(ps, qs, pb, r, tree=True):
    n = len(ps)
    tx = ["A", r"\overline{A}"] if n == 2 else [f"A_{i + 1}" for i in range(n)]
    giv = [f"$P({t})={num(p)}$" for t, p in zip(tx, ps) if p is not None] + [f"$P_{{{t}}}(B)={num(q)}$" for t, q in zip(tx, qs) if q is not None] + ([f"$P(B)={num(pb)}$"] if pb is not None else [])
    a = "$A$ و $B$ حادثتان مرتبطتان بتجربة عشوائية" if n == 2 else r"$A_1$ و $A_2$ و $A_3$ حوادث تشكّل تجزئة لمجموعة الإمكانيات $\Omega$، و $B$ حادثة"
    miss = [f"$P({t})$" for t, p in zip(tx, ps) if p is None] + [f"$P_{{{t}}}(B)$" for t, q in zip(tx, qs) if q is None] + [rf"$P_{{{t}}}(\overline{{B}})$" for t in tx]
    q = [("أكمل شجرة الاحتمالات الموافقة لهذه المعطيات." if tree else f"احسب {_join(miss)}.", [], 1),
         ("احسب " + _join([rf"$P({t}\cap B)$" for t in tx]) + ".", [], 1),
         (r"احسب $P(B)$، ثم استنتج $P(\overline{B})$." if pb is None else r"تحقّق من قيمة $P(B)$ باستعمال دستور الاحتمالات الكلية، ثم احسب $P(\overline{B})$.", [], 1)]
    s = ([r"علمًا أن الحادثة $B$ محققة، احسب " + _join([f"$P_B({t})$" for t in tx]) + "."] if r["P"] else []) + ([r"علمًا أن الحادثة $\overline{B}$ محققة، احسب " + _join([rf"$P_{{\overline{{B}}}}({t})$" for t in tx]) + "."] if r["P"] != 1 else [])
    q.append((s[0], [], 1) if len(s) == 1 else ("احسب الاحتمالات الشرطية التالية:", s, 1))
    if n == 2:
        q.append((r"احسب $P(A\cup B)$. هل الحادثتان $A$ و $B$ مستقلتان؟ علّل.", [], 1))
    return {"text": [("text", f"{a}، حيث: " + "، ".join(giv) + ".")] + [("svg", c) for k, c in r["free"][0][1] if k == "svg"], "q": q, "pre": []}


def two(g, indep, r, tree=True):
    tx = {"A": "P(A)", "B": "P(B)", "I": r"P(A\cap B)", "U": r"P(A\cup B)", "AB": "P_A(B)", "BA": "P_B(A)"}
    v = r["v"]
    miss = [f"${tx[k]}$" for k in tx if k in v and g.get(k) is None]
    q = [("احسب " + _join(miss) + "." if miss else "تحقّق من أن هذه المعطيات غير متناقضة.", [], 1), ("مثّل الحادثتين بمخطط، واكتب في كل منطقة احتمالها.", [], 1)]
    if tree and 0 < v["A"] < 1:
        q.append(("أنشئ شجرة الاحتمالات التي تبدأ بالحادثتين $A$ و $\\overline{A}$.", [], 1))
    q.append(("احسب " + _join([r"$P(\overline{A})$", r"$P(\overline{B})$", r"$P(A\cap \overline{B})$", r"$P(\overline{A}\cap B)$", r"$P(\overline{A}\cap \overline{B})$"] + ([r"$P_{\overline{A}}(B)$"] if v["A"] != 1 else [])) + ".", [], 1))
    if not indep:
        q.append(("هل الحادثتان $A$ و $B$ مستقلتان؟ علّل.", [], 1))
    return {"text": [("text", f"$A$ و $B$ حادثتان {'مستقلتان ' if indep else ''}مرتبطتان بتجربة عشوائية، حيث: " + "، ".join(f"${tx[k]}={num(p)}$" for k, p in g.items() if p is not None) + ".")] + [("svg", c) for k, c in r["free"][0][1] if k == "svg"], "q": q, "pre": []}


def law(ab, cond_, r):
    al = r["al"] is not None
    tab = r["free"][0][1]
    sym = any(x.has(G.AL) for x in r["xs"])
    its = [("text", "$X$ متغير عشوائي" + (" يمثّل الربح الجبري للاعب في لعبة" if sym else "") + "، قانون احتماله معرّف بالجدول التالي" + (r" ($\alpha$ عدد حقيقي)" if al or sym else "") + ":")] + [x for x in tab if x[0] != "svg"]
    q = [(r"عيّن قيمة العدد $\alpha$.", [], 1)] if al else []
    if sym:
        s = [r"احسب الأمل الرياضياتي $E(X)$ بدلالة $\alpha$."]
        if any(k == "text" and "عادلة" in c for k, c in r["full"][-1][1]):
            s += [r"عيّن قيمة $\alpha$ التي تكون من أجلها اللعبة عادلة.", r"عيّن قيم $\alpha$ التي تكون من أجلها اللعبة في صالح اللاعب."]
        q.append((s[0], [], 1) if len(s) == 1 else ("الأمل الرياضياتي:", s, 1))
    else:
        m = _moments("", "", ab, cond_, 1)
        q.append(("مميزات المتغير العشوائي $X$:", m[1], 1) if len(m[1]) > 1 else (m[1][0], [], 1))
    return {"text": its, "q": q, "pre": []}


def count(n, p, r):
    one = p == 1
    of = "عنصر واحد" if one else "عنصرين" if p == 2 else f"${p}$ {'عناصر' if p <= 10 else 'عنصرًا'}"
    acc = "عنصرًا واحدًا" if one else of
    els = "عنصر واحد" if n == 1 else "عنصرين مختلفين" if n == 2 else f"${n}$ {'عناصر مختلفة' if n <= 10 else 'عنصرًا مختلفًا'}"
    q = [(f"احسب عدد القوائم ذات {of} (الترتيب مهم والتكرار ممكن).", [], 1)]
    if p <= n:
        q += [(f"احسب عدد ترتيبات {of} (الترتيب مهم ولا تكرار).", [], 1), (f"احسب عدد توفيقات {of} (الترتيب غير مهم ولا تكرار).", [], 1)]
        if n <= 20:
            q.append(("بكم طريقة يمكن ترتيب كل عناصر المجموعة؟", [], 1))
    else:
        q.append(("هل يمكن تشكيل ترتيبات أو توفيقات في هذه الحالة؟ علّل.", [], 1))
    return {"text": [("text", f"مجموعة تحتوي على {els}. نختار منها {acc}.")], "q": q, "pre": r["free"]}


def binom(r):
    return {"text": [("text", "نعتبر العبارة التالية:"), ("math", r["head"])], "q": [("انشر هذه العبارة باستعمال دستور ثنائي الحد ومثلث باسكال.", [], len(r["full"]))], "pre": r["free"]}
