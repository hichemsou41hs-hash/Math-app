# -*- coding: utf-8 -*-
"""Sequences page: the exercise written in words from what the pupil typed, as in a Bac subject (see lessontext.Quiz)."""
import re

import lessonfig as F
import suites_engine as S
from lessontext import Quiz, find, listed

ALL = "من أجل كل عدد طبيعي $n$"
LEN = {2: "الحدين", 3: "الحدود"}


def _u(L):
    return listed(f"$u_{{{k}}}$" for k in L)


def _first(q, r, given=None, key="1"):
    """the first terms; given: the term written in the data is not asked"""
    sec = r["free"][-1]
    s = r.get("start", 0)
    L = [k for k in range(s, s + len(sec[1])) if k not in (given if isinstance(given, tuple) else (given,))]
    q.add(sec, key, f"احسب الحدود {_u(L)}." if len(L) > 2 else f"احسب الحدين {_u(L)}." if len(L) == 2 else f"احسب الحد {_u(L)}.")


def _guess(r):
    """what the drawing suggests, from the study already done"""
    st = r.get("study") or {}
    lim = r.get("limit")
    a = {1: "متزايدة تمامًا", -1: "متناقصة تمامًا"}.get(st.get("s")) if st.get("kind") == "inc" else "ليست رتيبة" if st.get("kind") == "dec" else None
    if not a or "const" in st:
        return None
    if st.get("p"):
        a += f" ابتداءً من الرتبة ${st['p'] + r.get('start', 0)}$"
    if lim is None:
        return f"نخمّن أن $(u_n)$ {a}."
    if lim.is_finite:
        t = S.L(lim) if S.short(lim)[1] else S.dec(lim)
        return f"نخمّن أن $(u_n)$ {a}، وأنها متقاربة نحو {'العدد' if S.short(lim)[1] else 'عدد قريب من'} ${t}$."
    return f"نخمّن أن $(u_n)$ {a}، وأنها تؤول إلى ${'+' if lim == S.sp.oo else '-'}\\infty$."


def _f_secs(r):
    return any("(x)" in t or "(x)" in "".join(str(c) for _, c in its) for t, its in r["full"])


def _prob(rest):
    """rank and property of a proof by induction"""
    return re.sub(r"^نبرهن بالتراجع أنه\s*", "", rest)


def _common(q, sec, r):
    """sections of the study of u_{n+1} = f(u_n); True when the section is known"""
    t, its = sec
    s0 = str(its[0][1]) if its else ""
    if t.startswith("حل المعادلة $f(x)=x$"):
        if "لا تقبل" in s0:
            w = r"بيّن أن المعادلة $f(x)=x$ لا تقبل حلًا في $\mathbb{R}$."
        else:
            w = "حل المعادلة $f(x)=x$" + (" (تُعطى قيم مقربة للحلول)." if any("قيمته المقربة" in str(c) for _, c in its) else ".")
        q.add(sec, "f", w)
    elif t == "اتجاه تغير الدالة $f$":
        q.add(sec, "f", f"ادرس اتجاه تغير الدالة $f$ على المجال ${find(r'على [$](I=[^$]+)[$]', its)}$.")
    elif t.startswith("البرهان بالتراجع"):
        rk = re.match(r"نبرهن بالتراجع أنه (.*?): الخاصية", s0)[1]
        q.add(sec, "u", ("باستعمال اتجاه تغير الدالة $f$، " if (r.get("study") or {}).get("way") == "f" else "") + f"برهن بالتراجع أنه {rk}: ${its[1][1]}$.")
    elif t == "اتجاه تغير المتتالية":
        q.add(sec, "u", "هل المتتالية $(u_n)$ رتيبة؟ برّر إجابتك." if "ليست رتيبة" in str(its[-1][1]) else "ادرس اتجاه تغير المتتالية $(u_n)$.")
    elif t == "التقارب والنهاية":
        q.add(sec, "u", "استنتج أن المتتالية $(u_n)$ متقاربة، ثم احسب نهايتها.")
    elif t == "النهاية" and "نفرض" in s0:
        q.add(sec, "u", "بيّن أن المتتالية $(u_n)$ غير متقاربة، ثم استنتج نهايتها.")
    elif t == "تخمين النهاية":
        q.add(sec, "u", "نقبل أن المتتالية $(u_n)$ متقاربة. عيّن نهايتها.")
    elif t in ("طبيعة المتتالية", "المتتالية ثابتة") and "ثابتة" in "".join(str(c) for _, c in its) and "حسابية" not in s0 + str(its[-1][1]) and "هندسية" not in str(its[-1][1]):
        p = re.search(r"ابتداءً من الرتبة \$\d+\$", "".join(str(c) for _, c in its))
        q.add(sec, "u", f"بيّن أن المتتالية $(u_n)$ ثابتة{' ' + p[0] if p else ''}.")
    else:
        return False
    return True


def _limit_again(its, known):
    w = "".join(str(c) for _, c in its)
    if "ليس لها نهاية" in w or "ليس لها" in w:
        return "هل للمتتالية $(u_n)$ نهاية؟ برّر إجابتك."
    return "تحقّق من نهاية المتتالية $(u_n)$ باستعمال عبارة حدها العام." if known else r"احسب $\lim_{n\to+\infty} u_n$."


def _sum_of(its, name="S"):
    return find(rf"({name}_\{{?n\}}?=[^$]*?)(?:\$|$)", its[:1])


def _sum(q, sec):
    """S_n, T_n, the product"""
    t, its = sec
    lead, one = "احسب بدلالة $n$:", "احسب بدلالة $n$"
    if t.startswith("المجموع"):
        x = _sum_of(its, "T") if "T_n" in t else _sum_of(its)
        q.add(sec, "s", f"المجموع ${x}$.", lead, one)
    elif t == "الجداء":
        if find("w_n=([^$]+)", its[:1]):
            p = re.match(r"(w_\S+\\cdots\\times w_\{n\})", str(its[-1][1]))[1]
            q.add(sec, "s", f"الجداء ${p}$ حيث $w_n={find('w_n=([^$]+)', its[:1])}$.", lead, one)
        else:
            q.add(sec, "s", f"الجداء ${its[0][1]}$.", lead, one)
    else:
        return False
    return True


# ------------------------------------------------------------------ u_{n+1} = f(u_n), with v_n found by the method or given
def rec(r, f, u0, s, d, h=None):
    """d: data of the drawing (suites._solve) ; h: LaTeX «v_{n}=…» of the sequence given with u_n"""
    q = Quiz()
    al = S.Ix(s).all
    P = S.sp.Poly(f, S.x, S.n) if f.has(S.n) and f.is_polynomial(S.x, S.n) and f.as_poly(S.x, S.n).total_degree() == 1 else None
    step = S.lin([(P.coeff_monomial(S.x), "u_{n}"), (P.coeff_monomial(S.n), "n"), (P.coeff_monomial(1), "")]) if P else S.L(f.subs(S.x, S.U))
    text = [("text", f"$(u_n)$ المتتالية العددية المعرفة بحدها الأول $u_{{{s}}}={S.L(u0)}$، و{al}:"), ("math", "u_{n+1}=" + step)]
    k = F.steps_seen(d) if d.get("curve") else 0
    if not f.has(S.n) and (k > 1 or _f_secs(r)):
        text.append(("text", "نضع $u_{n+1}=f(u_n)$، حيث $f$ هي الدالة العددية المعرفة بـ:"))
        text.append(("math", "f(x)=" + S.L(f)))
    _first(q, r, s)
    if k > 1:
        text += [("text", r"في الشكل المرفق: $(C_f)$ المنحنى الممثل للدالة $f$ و $(\Delta)$ المستقيم ذو المعادلة $y=x$ في معلم متعامد ومتجانس."), ("fig", F.staircase(d, 0, 78.0))]
        g = _guess(r)
        its = [("text", rf"ننقل $u_{{{s}}}$ على محور الفواصل، نصعد عموديًا إلى $(C_f)$ فنجد الترتيبة $u_{{{s + 1}}}$، ثم ننتقل أفقيًا إلى $(\Delta)$ وننزل إلى محور الفواصل، ونعيد العملية نفسها:"),
               ("fig", F.staircase(d, k))] + ([("ok", g)] if g else [])
        q.add(("تمثيل الحدود على محور الفواصل", its), "1", f"أعد رسم الشكل، ثم مثّل على محور الفواصل، دون حسابها، الحدود {_u(range(s, s + k + 1))} مبرزًا خطوط الإنشاء" +
              ("، وضع تخمينًا حول اتجاه تغير المتتالية $(u_n)$" + ("" if r.get("limit") is None else " ونهايتها") if g else "") + ".")
    known = False
    done = {t for t, _ in r["full"]}
    for sec in r["full"]:
        t, its = sec
        body = "".join(str(c) for _, c in its)
        lead = f"نعتبر المتتالية $(v_n)$ المعرفة {al} بـ: ${h}$." if h else ""
        if t in ("التقارب والنهاية", "النهاية") and _common(q, sec, r):
            known = True
        elif _common(q, sec, r) or _sum(q, sec):
            pass
        elif t == "طبيعة المتتالية وعبارة الحد العام":
            w = "حسابية" if "حسابية" in body else "هندسية"
            q.add(sec, "v", f"بيّن أن المتتالية $(u_n)$ {w} يُطلب تعيين أساسها، ثم اكتب $u_n$ بدلالة $n$" + (" واحسب نهايتها." if w == "حسابية" else "."))
        elif t == "المتتالية المساعدة":
            w = "حسابية" if "حسابية" in str(its[-1][1]) else "هندسية"
            v = next(m[1] for _, c in its for m in [re.search(r"(?:^|\$)(v_\{n\}=[^$]+)", str(c))] if m)
            if "alpha" in body:
                q.add(sec, "v", r"عيّن العددين الحقيقيين $\alpha$ و $\beta$ حتى تكون المتتالية $(v_n)$ المعرفة بـ $v_n=u_n-\alpha n-\beta$ هندسية، ثم حدّد أساسها وحدها الأول.")
            else:
                q.add(sec, "v", f"بيّن أن المتتالية $(v_n)$ {w} يُطلب تعيين أساسها وحدها الأول.", f"نعتبر المتتالية $(v_n)$ المعرفة {al} بـ: ${v}$.")
        elif t.startswith("طبيعة المتتالية $(v_n)$"):
            w = str(its[-1][1])
            if "نخمّن" in w:
                x = "احسب $v_{%d}$ ، $v_{%d}$ و $v_{%d}$، ثم ضع تخمينًا حول طبيعة المتتالية $(v_n)$ وأساسها." % (s, s + 1, s + 2)
            elif "ليست حسابية" in w:
                x = "احسب $v_{%d}$ ، $v_{%d}$ و $v_{%d}$. هل المتتالية $(v_n)$ حسابية؟ هل هي هندسية؟" % (s, s + 1, s + 2)
            elif "ثابتة" in w:
                x = "بيّن أن المتتالية $(v_n)$ ثابتة."
            else:
                x = f"بيّن أن المتتالية $(v_n)$ {'حسابية' if 'حسابية' in w else 'هندسية'} يُطلب تعيين أساسها وحدها الأول."
            q.add(sec, "v", x, lead)
        elif t == "كتابة $v_n$ بدلالة $n$":
            q.add(sec, "v", "اكتب $v_n$ بدلالة $n$" + ("، ثم استنتج $u_n$ بدلالة $n$." if "استنتاج $u_n$ بدلالة $n$" in done else "."), lead)
        elif t == "استنتاج $u_n$ بدلالة $n$":
            q.add(sec, "v", None if "كتابة $v_n$ بدلالة $n$" in done else "استنتج $u_n$ بدلالة $n$.", lead)
        elif t in ("عبارة الحد العام", "عبارة الحد العام والنهاية"):
            q.add(sec, "v", ("اكتب $v_n$ بدلالة $n$، ثم استنتج $u_n$ بدلالة $n$" if "v_{n}" in body else "اكتب $u_n$ بدلالة $n$") + (r" واحسب $\lim_{n\to+\infty} u_n$." if r"\lim" in body else "."))
        elif t == "النهاية بدلالة عبارة الحد العام":
            q.add(sec, "v", _limit_again(its, known), lead)
        else:
            return None
    return q.out(text)


# ------------------------------------------------------------------ u_n = g(n)
def explicit(r, head):
    q, p0 = Quiz(), r["start"]
    text = [("text", f"$(u_n)$ المتتالية العددية المعرفة {S._rank(p0)} بـ:"), ("math", head)]
    _first(q, r)
    for sec in r["full"]:
        t, its = sec
        body = "".join(str(c) for _, c in its)
        if t == "طبيعة المتتالية":
            q.add(sec, "u", f"بيّن أن المتتالية $(u_n)$ {'حسابية' if 'حسابية' in body else 'هندسية'} يُطلب تعيين أساسها وحدها الأول.")
        elif t == "اتجاه تغير المتتالية":
            q.add(sec, "u", "هل المتتالية $(u_n)$ رتيبة؟ برّر إجابتك." if "ليست رتيبة" in body else "بيّن أن المتتالية $(u_n)$ ثابتة." if "ثابتة" in body else "ادرس اتجاه تغير المتتالية $(u_n)$.")
        elif t == "النهاية":
            q.add(sec, "u", r"احسب $\lim_{n\to+\infty} u_n$." if r"\lim" in body else "هل للمتتالية $(u_n)$ نهاية؟ برّر إجابتك.")
        elif t == "حصر حدود المتتالية":
            q.add(sec, "u", f"استنتج أنه {S._rank(p0)}: ${its[-1][1]}$.")
        elif not _sum(q, sec):
            return None
    return q.out(text)


# ------------------------------------------------------------------ arithmetic or geometric: two data, or two equations
def _closing(q, sec, two=False):
    t = re.sub(r" \(الحالة .*\)$", "", sec[0])
    if t == "عبارة الحد العام":
        q.add(sec, "n", "اكتب $u_n$ بدلالة $n$.")
    elif t == "اتجاه التغير والنهاية":
        lost = any("ليس لها نهاية" in str(c) for _, c in sec[1])
        q.add(sec, "n", "ادرس في كل حالة اتجاه تغير المتتالية $(u_n)$ وسلوكها عند $+\\infty$." if two else "ادرس اتجاه تغير المتتالية $(u_n)$" + ("، وهل لها نهاية؟" if lost else " ثم عيّن نهايتها."))
    elif t == "المجموع":
        q.add(sec, "s", f"احسب بدلالة $n$ المجموع ${_sum_of(sec[1])}$.")
    else:
        return False
    return True


def _name(kind):
    return "حسابية" if kind == "a" else "هندسية"


def known(r, kind, p, up, q_, uq, ratio, s):
    q, sy = Quiz(), "r" if kind == "a" else "q"
    first = f"حدها الأول $u_{{{p}}}={S.L(up)}$" if p == s else f"حيث $u_{{{p}}}={S.L(up)}$"
    text = [("text", f"$(u_n)$ متتالية {_name(kind)} " + (f"{first} وأساسها ${sy}={S.L(ratio)}$." if ratio is not None else f"حدها الأول $u_{{{s}}}$ وأساسها ${sy}$، حيث: $u_{{{p}}}={S.L(up)}$ و $u_{{{q_}}}={S.L(uq)}$."))]
    two = len(r["cases"]) > 1
    if len(r["free"]) > 1:
        q.add(r["free"][0], "1", f"عيّن القيم الممكنة للأساس ${sy}$." if two else f"احسب الأساس ${sy}$.")
    if not two:                      # the first terms are those of one sequence only
        _first(q, r, p if ratio is not None else (p, q_))
    for sec in r["full"]:
        if not _closing(q, sec, two):
            return None
    return q.out(text)


def system(r, kind, eqs, s, cond):
    q, sy = Quiz(), "r" if kind == "a" else "q"
    c = {"": "", "pos": " حدودها موجبة تمامًا", "inc": " متزايدة تمامًا", "dec": " متناقصة تمامًا"}[cond]
    text = [("text", f"$(u_n)$ متتالية {_name(kind)}{c}، حدها الأول $u_{{{s}}}$ وأساسها ${sy}$، حيث:"), ("math", eqs)]
    many = len(r["first"]) > 1
    for i, sec in enumerate(r["full"]):
        if not i:
            q.add(sec, "1", f"عيّن الحد الأول $u_{{{s}}}$ والأساس ${sy}$" + (" (يوجد أكثر من حل)." if many else "."))
        elif sec[0].startswith("النتيجة"):
            q.add(sec, "1", q.g[0][3][0])
            if not many:
                _first(q, r, s, "n")
        elif not _closing(q, sec, many):
            return None
    return q.out(text)
