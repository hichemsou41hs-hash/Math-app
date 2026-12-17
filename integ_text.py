# -*- coding: utf-8 -*-
"""Page of antiderivatives and integrals: the exercise written in words from what the pupil typed, as in a Bac subject (see lessontext.Quiz)."""
import re

import lessonfig as F
from integ_engine import NO
from integ_tex import L
from lessontext import Quiz, find, listed


def _by(its, what):
    """the method is named in the question when the solution needs it, as in the Bac"""
    w = "".join(str(c) for k, c in its if k == "text")
    if "التكامل بالتجزئة" in w:
        return f"باستعمال التكامل بالتجزئة، عيّن {what}."
    if "مجموع كسور بسيطة" in w:
        return f"اكتب العبارة على شكل مجموع كسور بسيطة، ثم عيّن {what}."
    return f"عيّن {what}."


def _lost(r):
    return any(c == NO for _, its in r["full"] for k, c in its if k == "text")


def prim(r):
    if _lost(r):
        return None
    q = Quiz()
    dom = r["free"][0]
    I = dom[1][0][1][2:]
    text = [("text", f"$f$ الدالة العددية المعرفة على المجال $I={I}$ بـ:"), ("math", r["head"])]
    q.add(dom, "1", "بيّن أن الدالة $f$ تقبل دوالًا أصلية على المجال $I$.")
    for sec in r["full"]:
        t, its = sec
        if t.startswith("تعيين دالة أصلية"):
            q.add(sec, "2", _by(its, "دالة أصلية للدالة $f$ على المجال $I$"))
        elif t.startswith("كل الدوال"):
            q.add(sec, "2", "استنتج كل الدوال الأصلية للدالة $f$ على المجال $I$.")
        elif t.startswith("الدالة الأصلية التي تحقق"):
            q.add(sec, "2", f"عيّن الدالة الأصلية $F$ للدالة $f$ على $I$ التي تحقق {re.search(r'[$][^$]+[$]', t)[0]}.")
        elif t == "التحقق":
            q.add(sec, "3", "تحقّق من النتيجة بحساب $F'(x)$.")
        else:
            return None
    return q.out(text)


def integral(r, a, b):
    if _lost(r) or len(r["full"]) < 2:
        return None
    q = Quiz()
    lo, hi = (a, b) if float(a.evalf()) <= float(b.evalf()) else (b, a)
    seg = rf"\left[{L(lo)};{L(hi)}\right]"
    f = re.search(r"\\int_\{.*", r["head"])
    text = [("text", f"$f$ الدالة العددية المعرفة على المجال ${seg}$ بـ:"), ("math", "f(x)=" + L(r["f"])), ("text", "نعتبر العدد الحقيقي $I$ حيث:"), ("math", rf"I=\int_{{{L(a)}}}^{{{L(b)}}} f(x)\,\mathrm{{d}}x")]
    assert f
    odd = any(t.startswith("ملاحظة") and "فردية" in t for t, _ in r["full"])
    many = any(t == "علاقة شال" for t, _ in r["full"])
    pos = min(y for x, y in r["plot"]["f"] if y is not None and r["plot"]["area"][0] <= x <= r["plot"]["area"][1]) > -1e-9
    for sec in r["full"]:
        t, its = sec
        if t.startswith("ملاحظة"):
            q.add(sec, "1", "بيّن أن الدالة $f$ زوجية، ثم استنتج أن $" + its[1][1] + "$." if "زوجية" in t else "بيّن أن الدالة $f$ فردية، ثم استنتج قيمة العدد $I$.")
        elif t == "علاقة شال":
            q.add(sec, "2", "اكتب $f(x)$ دون رمز القيمة المطلقة، ثم احسب العدد $I$ باستعمال علاقة شال.")
        elif many and (t.startswith("دالة أصلية على") or t.startswith("حساب $I_") or t == "النتيجة"):
            q.add(sec, "2")
        elif t == "تعيين دالة أصلية":
            q.add(sec, "2", _by(its, f"دالة أصلية للدالة $f$ على المجال ${seg}$"))
        elif t == "حساب التكامل":
            q.add(sec, "2", "تحقّق من قيمة العدد $I$ باستعمال الدالة الأصلية." if odd else "استنتج القيمة المضبوطة للعدد $I$.")
        elif t == "القيمة المتوسطة":
            if pos and r["plot"].get("mean"):
                sec = (t, its + [("text", "التفسير البياني: مساحة الحيز المظلل تحت $(C_f)$ تساوي مساحة المستطيل الذي ارتفاعه $m$ (الخط المتقطع):"), ("fig", F.area(r["plot"], "التكامل", h=62.0, mean=True))])
            q.add(sec, "3", f"احسب القيمة المتوسطة $m$ للدالة $f$ على المجال ${seg}$" + (" وفسّرها بيانيًا." if pos and r["plot"].get("mean") else "."))
        elif t == "حصر التكامل":
            q.add(sec, "3", f"باستعمال اتجاه تغير الدالة $f$، بيّن دون حساب التكامل أن: ${its[-1][1]}$.")
        else:
            return None
    return q.out(text)


def _plane(ci, cj):
    if ci == cj:
        u = "" if ci == 1 else rf"، وحدة الطول فيه ${_cm(ci)}\,\mathrm{{cm}}$"
        return rf"المستوي منسوب إلى معلم متعامد ومتجانس $(O;\vec{{i}},\vec{{j}})${u}."
    return rf"المستوي منسوب إلى معلم متعامد $(O;\vec{{i}},\vec{{j}})$ حيث $\|\vec{{i}}\|={_cm(ci)}\,\mathrm{{cm}}$ و $\|\vec{{j}}\|={_cm(cj)}\,\mathrm{{cm}}$."


def _cm(v):
    return f"{float(v):g}".replace(".", "{,}")


def area(r, f, g, a, b, ci, cj, line):
    if _lost(r):
        return None
    q = Quiz()
    axis = g is None or g == 0
    lam = r["plot"].get("lam")
    A = r"\mathcal{A}(\lambda)" if lam else r"\mathcal{A}"
    other = "محور الفواصل" if axis else r"المستقيم $(\Delta)$" if line else "المنحنى $(C_g)$"
    text = [("text", _plane(ci, cj) + " $(C_f)$ هو المنحنى الممثل للدالة $f$ المعرفة بـ:"), ("math", "f(x)=" + L(f))]
    if line:
        text.append(("text", rf"و $(\Delta)$ هو المستقيم ذو المعادلة $y={L(g)}$."))
    elif not axis:
        text += [("text", "و $(C_g)$ هو المنحنى الممثل للدالة $g$ المعرفة بـ:"), ("math", "g(x)=" + L(g))]
    s0 = str(r["full"][0][1][0][1])
    if a is None:
        text.append(("text", rf"نرمز بـ ${A}$ إلى مساحة الحيز المستوي المحصور بين $(C_f)$ و{other}."))
    else:
        rng = re.search(r"حيث \$([^$]+)\$", s0) if lam else None
        text.append(("text", (rf"$\lambda$ عدد حقيقي حيث ${rng[1]}$. " if rng else "") + rf"نرمز بـ ${A}$ إلى مساحة الحيز المستوي المحدد بـ $(C_f)$ و{other} والمستقيمين اللذين معادلتاهما $x={L(a)}$ و $x={L(b)}$."))
    name = "f(x)" if axis else "f(x)-y" if line else "f(x)-g(x)"
    for sec in r["full"]:
        t, its = sec
        if t == "الإشارة والوضع النسبي":
            seg = find(r"على \$(\\left\[.*?\\right\])\$", its) or find(r"المجال \$(\\left\[.*?\\right\])\$", its)
            if not seg and a is not None and a.is_number and b.is_number:
                seg = rf"\left[{L(min(a, b, key=lambda v: float(v.evalf())))};{L(max(a, b, key=lambda v: float(v.evalf())))}\right]"
            on = f" على المجال ${seg}$" if seg and a is not None else ""
            w = ("عيّن " + ("فاصلتي نقطتي" if sum(1 for c in its[-1][1][1] if c == "$0$") == 2 else "فواصل نقط") + f" تقاطع $(C_f)$ و{other}، ثم ادرس" if a is None else "ادرس") + \
                (f" إشارة ${name}${on} واستنتج " if a is None else f" إشارة ${name}${on}، ثم استنتج ") + ("وضعية المنحنى $(C_f)$ بالنسبة إلى محور الفواصل." if axis else f"الوضع النسبي للمنحنى $(C_f)$ و{other}." if line else "الوضع النسبي للمنحنيين $(C_f)$ و $(C_g)$.")
            q.add((t, its + [("text", "الحيز المطلوب مظلّل في الشكل" + (r" (من أجل قيمة اختيارية للعدد $\lambda$):" if lam else ":")), ("fig", F.area(r["plot"], "الحيز المطلوب"))]), "1", w)
        elif t == "كتابة المساحة بالتكامل":
            q.add(sec, "2", f"اكتب المساحة ${A}$ باستعمال التكامل.")
        elif t.startswith("دالة أصلية للدالة"):
            q.add(sec, "2", "عيّن دالة أصلية للدالة $f$." if axis and "التجزئة" not in str(its) else _by(its, "دالة أصلية للدالة $f$" if axis else f"دالة أصلية للدالة $h$ حيث $h(x)={name}$"))
        elif t == "حساب المساحة":
            q.add(sec, "2", rf"احسب المساحة ${A}$ بوحدة المساحة $(\mathrm{{u.a}})$.")
        elif t.startswith("حساب المساحة بدلالة"):
            q.add(sec, "2", rf"احسب ${A}$ بدلالة $\lambda$ بوحدة المساحة $(\mathrm{{u.a}})$.")
        elif t == "المساحة بالسنتيمتر المربع":
            q.add(sec, "2", rf"استنتج ${A}$ بالسنتيمتر المربع $(\mathrm{{cm}}^{{2}})$.")
        elif t == "نهاية المساحة":
            q.add(sec, "3", f"احسب ${find(r'^(.lim_.*?) .mathcal', its, ('result',))} {A}$.")
        elif t.startswith("حجم المجسم"):
            q.add(sec, "3", f"احسب، بوحدة الحجوم، الحجم $V$ للمجسم الناتج عن دوران المنحنى $(C_f)$ حول محور الفواصل على المجال ${find(r'على [$](.*?)[$]', its)}$.")
        else:
            return None
    return q.out(text)


def check(r, F_, f):
    q = Quiz()
    I = find(r"على \$(.*?)\$", r["full"][0][1])
    cs = sorted((s.name for s in F_.free_symbols if s.name != "x"))
    text = [("text", f"$F$ و $f$ الدالتان العدديتان المعرفتان على ${I}$ بـ:"), ("math", "F(x)=" + L(F_)), ("math", "f(x)=" + L(f))]
    if cs:
        text.append(("text", f"حيث {listed(f'${c}$' for c in cs)} {'عدد حقيقي' if len(cs) == 1 else 'عددان حقيقيان' if len(cs) == 2 else 'أعداد حقيقية'}."))
    for sec in r["full"]:
        t, its = sec
        if t == "حساب $F'(x)$":
            q.add(sec, "1", f"احسب $F'(x)$ من أجل كل $x$ من ${I}$.")
        elif t == "المطابقة مع $f(x)$":
            if len(its) < 2:
                return None
            q.add(sec, "2", f"عيّن {'العدد الحقيقي' if len(cs) == 1 else 'العددين الحقيقيين' if len(cs) == 2 else 'الأعداد الحقيقية'} {listed(f'${c}$' for c in cs)} حتى تكون $F$ دالة أصلية للدالة $f$ على ${I}$.")
        elif t == "النتيجة":
            q.add(sec, "2", "استنتج عبارة دالة أصلية للدالة $f$.")
        elif t == "الخلاصة":
            q.add(sec, "2", f"استنتج أن $F$ دالة أصلية للدالة $f$ على ${I}$." if "ليست" not in str(its[0][1]) else f"هل الدالة $F$ دالة أصلية للدالة $f$ على ${I}$؟ برّر إجابتك.")
        else:
            return None
    return q.out(text)
