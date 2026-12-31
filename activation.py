"""Free graph + activation code, one code per phone (teacher 2026-12-16: «يكتب عبارة الدالة فيظهر له الرسم فقط دون
المناقشة البيانية والمشتقة والأسئلة الباقية ولا يستطيع تحميل ملف pdf»).

Free: the curve of any function, the ready examples and a few exercises of the pupil (trial.py). With a code: limits, derivative, variations, questions, graphical discussion, PDF.
The code comes with the files of one level (prices: library/catalog.json). The phone's number and its code are kept by
the page around the app (../index.html), through the invisible component gate/index.html.
The code = HMAC-SHA256(secret, phone number), checked here on the server. The secret is ONLY in the Streamlit secrets
(ACTIVATION_SECRET) and in the teacher's private key folder, never in this public repository.
No secret = no activation: the whole app stays open.
The code also says which offer was paid (2026-12-24): HMAC(secret, number|offer), one code per offer; the code of the app
alone is the one of before. A phone keeps all its codes, one after the other; the files it may download: owns().
A number and a code copied to another phone do not open it: the number comes from a key that never leaves the phone, and
the phone signs a new question at each opening (phonekey.py). Phones activated before that change have an old random
number: until OLD_UNTIL they are moved to their new number, with its code, without the pupil doing anything.
"""
import datetime
import functools
import hashlib
import hmac
import os
import secrets
import threading

import streamlit as st
import streamlit.components.v1 as components

import offline
import phonekey
import trial

OLD_UNTIL = datetime.date(2027, 3, 31)
ALPHA = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
# offer -> the files it holds; every offer but «maj» also opens the app
OFFERS = {"app": (), "1as": ("1as",), "2as": ("2as",), "3as": ("3as",), "maj": ("maj",), "all": ("1as", "2as", "3as", "maj")}
_gate = components.declare_component("gate", path=os.path.join(os.path.dirname(os.path.abspath(__file__)), "gate"))

CSS = """<style>
div.st-key-act_gate { position: absolute; width: 1px; height: 1px; overflow: hidden; opacity: 0; pointer-events: none; }
.act-card { direction: rtl; text-align: right; background: linear-gradient(160deg, rgba(28,51,82,.95), rgba(15,28,46,.95));
            border: 1px solid #E8B56A; border-radius: 16px; padding: 16px 18px; margin: 8px 0 12px 0; color: #E9F1F4;
            font-size: 16px; line-height: 1.9; }
.act-card h3 { color: #FFD700 !important; font-size: 21px; margin: 0 0 6px 0; padding: 0; text-align: right; }
.act-card b { color: #FFD700; }
.act-card ul { margin: 4px 0; padding-right: 20px; }
.act-step { direction: rtl; text-align: right; color: #8FD6E8; font-weight: bold; font-size: 16px; margin: 10px 0 2px 0; }
.act-ok { direction: rtl; display: table; margin: 0 auto; padding: 3px 14px; border-radius: 20px; background: rgba(74,222,128,.10); border: 1px solid rgba(74,222,128,.35); color: #86EFAC; font-size: 13px; font-weight: 700; }
/* the moving button: a slow beat and a light passing over it (transform only: nothing is painted again, light for a phone) */
@keyframes actBeat { 0%,100% { transform: scale(1); } 50% { transform: scale(1.035); } }
@keyframes actShine { 0% { transform: translateX(0); } 45%,100% { transform: translateX(608%); } }
.stApp div.st-key-act_sub button[kind], .stApp div.st-key-act_sub2 button[kind] { position: relative; overflow: hidden; min-height: 58px; border: 0 !important;
  background: linear-gradient(135deg,#C2410C,#F59E0B 55%,#FCD34D) !important; border-radius: 16px !important; box-shadow: 0 0 18px rgba(232,181,106,.7) !important; will-change: transform; animation: actBeat 1.8s ease-in-out infinite; }
.stApp div.st-key-act_sub button::after, .stApp div.st-key-act_sub2 button::after { content: ""; position: absolute; top: 0; bottom: 0; width: 28%; left: -40%;
  background: linear-gradient(100deg, transparent, rgba(255,255,255,.65), transparent); animation: actShine 2.8s ease-in-out infinite; }
.stApp div.st-key-act_sub button[kind] p, .stApp div.st-key-act_sub2 button[kind] p { color: #1F1300 !important; font-size: 23px !important; font-weight: 900 !important; }
@media (prefers-reduced-motion: reduce) { .stApp div.st-key-act_sub button[kind], .stApp div.st-key-act_sub2 button[kind], .stApp div.st-key-act_sub button::after, .stApp div.st-key-act_sub2 button::after { animation: none; } }
/* one offer = a drawn card with the real (invisible) button laid over it */
div[class*="st-key-act_card_"] { position: relative; }
div[class*="st-key-act_card_"] div[class*="st-key-act_of_"] { position: absolute !important; inset: 0; z-index: 2; width: 100% !important; height: 100% !important; }
div[class*="st-key-act_card_"] div[class*="st-key-act_of_"] div, div[class*="st-key-act_card_"] div[class*="st-key-act_of_"] button { width: 100% !important; height: 100% !important; min-height: 0 !important; margin: 0 !important; }
div[class*="st-key-act_card_"] div[class*="st-key-act_of_"] button { opacity: 0; cursor: pointer; }
div[class*="st-key-act_card_"]:active .act-offer { transform: scale(.985); }
div[class*="st-key-act_card_"]:has(button:focus-visible) .act-offer { outline: 3px solid #8FD6E8; }
.act-offer { position: relative; direction: rtl; display: flex; align-items: center; gap: 12px; background: linear-gradient(150deg,#1A314E,#101F33);
  border: 1px solid rgba(143,214,232,.32); border-radius: 18px; padding: 14px 16px; color: #E9F1F4; box-shadow: 0 6px 18px rgba(0,0,0,.3); transition: transform .12s, border-color .2s; }
.act-offer .dot { flex: 0 0 24px; height: 24px; border-radius: 50%; border: 2px solid #8FD6E8; display: flex; align-items: center; justify-content: center; font-size: 15px; font-weight: 900; color: transparent; }
.act-offer .txt { flex: 1; min-width: 0; text-align: right; }
.act-offer .t { font-size: 18px; font-weight: 800; line-height: 1.4; }
.act-offer .s { font-size: 13.5px; color: #B6C7D6; line-height: 1.6; }
.act-offer .p { text-align: center; color: #FFD27A; font-size: 25px; font-weight: 900; line-height: 1.05; }
.act-offer .p small { display: block; font-size: 13px; font-weight: 700; color: #B6C7D6; margin-top: 3px; }
div[class*="st-key-act_card_"] { margin-bottom: 4px; }
.stApp div[class*="st-key-act_card_"] [data-testid="stMarkdownContainer"] { margin-bottom: 0 !important; }
.act-offer.best { border: 2px solid #E8B56A; padding-top: 20px; margin-top: 12px; }
.act-offer .rib { position: absolute; top: -13px; right: 18px; background: linear-gradient(135deg,#F59E0B,#FCD34D); color: #1F1300; font-size: 13px; font-weight: 900; border-radius: 20px; padding: 2px 14px; }
.act-offer.on { border: 2px solid #4ADE80; background: linear-gradient(150deg,#15402F,#0F2A22); }
.act-offer.on .dot { background: #4ADE80; border-color: #4ADE80; color: #06281A; }
.act-offer *, .act-card, .act-step { font-family: 'Tajawal', sans-serif; }
.act-dev { direction: rtl; display: flex; justify-content: space-between; align-items: center; }
.stApp div.st-key-act_code button, .stApp div.st-key-act_code2 button { min-height: 44px; border-radius: 14px !important; background: rgba(52,211,153,.10) !important; border: 1px solid rgba(52,211,153,.55) !important; }
.stApp div.st-key-act_code button p, .stApp div.st-key-act_code2 button p { color: #6EE7B7 !important; font-size: 17px !important; font-weight: 800 !important; }
.stApp div.st-key-act_dev [data-testid="stCode"] pre { background: #0B1826 !important; border: 1px dashed #E8B56A; border-radius: 14px; }
.stApp div.st-key-act_dev [data-testid="stCode"] code { display: block; direction: ltr; text-align: center; font-size: 25px !important; font-weight: 700; letter-spacing: 4px; color: #FFD27A !important; }
.stApp div.st-key-act_box { background: rgba(17,35,54,.78); border: 1px solid rgba(143,214,232,.3); border-radius: 18px; padding: 14px 16px 16px; margin-top: 8px; }
.act-net { direction: rtl; text-align: center; color: #B6C7D6; font-size: 14px; margin-top: 8px; }
.stApp div.st-key-act_box input { text-align: center; direction: ltr; letter-spacing: 3px; }
.stApp div.st-key-act_box button[kind^="primary"] { background: linear-gradient(135deg,#34D399,#16A34A) !important; border: 0 !important; border-radius: 14px !important; min-height: 50px; }
.stApp div.st-key-act_box button[kind^="primary"] p { color: #fff !important; font-size: 18px !important; font-weight: 900 !important; }
</style>"""
WHAT = ("<ul><li>المناقشة البيانية حسب قيم m</li><li>النهايات والمشتقة خطوة خطوة</li><li>جدول التغيرات والمقاربات والوضع النسبي</li>"
        "<li>أدوات الدروس: الحل الكامل للمتتاليات والدوال الأصلية والتكامل والمساحات والاحتمالات والأعداد والحساب والأعداد المركبة والهندسة في الفضاء</li><li>أسئلة البكالوريا (المماس، التناظر…)</li><li>تحميل الدراسة في ملف PDF</li></ul>")


def norm(s):
    s = "".join(ch for ch in str(s or "").upper() if ch.isascii() and ch.isalnum())
    return s.replace("I", "1").replace("L", "1").replace("O", "0").replace("U", "V")


def make_code(secret, dev, offer="app"):
    h = hmac.new(secret.encode(), ("graphical|" + norm(dev) + ("" if offer == "app" else "|" + offer)).encode(), hashlib.sha256).digest()
    v = int.from_bytes(h[:5], "big")
    return "".join(ALPHA[(v >> (35 - 5 * i)) & 31] for i in range(8))


def dash(s):
    s = norm(s)
    return s[:4] + "-" + s[4:] if len(s) == 8 else s


def _secret():
    try:
        return str(st.secrets["ACTIVATION_SECRET"]).strip()
    except Exception:
        return ""


def enabled():
    return offline.ON or bool(_secret())


def _state():
    if "act" not in st.session_state:
        st.session_state.act = {"dev": "", "code": "", "ok": False, "play": False}
    a = st.session_state.act
    a.setdefault("nonce", secrets.token_hex(16))      # the question this phone must sign: a new one each time the app is opened
    for k, v in (("old", ""), ("why", ""), ("key", False), ("pass", ""), ("ask", ""), ("seen", 0), ("to", "")):
        a.setdefault(k, v)
    a.setdefault("free", {})
    return a


def _bought(dev, codes):
    """{code: offer}: the codes that were made for this number, among those the phone keeps, one after the other: codes of
    8 signs, and passes (offline.py) for the app without internet, which has no secret and reads the passes only"""
    s, dev, i, out = norm(codes)[:2000], norm(dev), 0, {}
    if len(dev) != 8 or not s:
        return out
    good = {} if offline.ON else {o: make_code(_secret(), dev, o) for o in OFFERS}
    key = offline.PUBLIC if offline.ON else _public(_secret()) if len(s) >= offline.SIZE else ""
    while i + 8 <= len(s):
        one, c = s[i:i + offline.SIZE], s[i:i + 8]
        if len(one) == offline.SIZE and (o := offline.offer_of(dev, one, key)):
            out[one] = o
            i += offline.SIZE
            continue
        out |= {c: o for o, g in good.items() if hmac.compare_digest(g, c)}
        i += 8
    return out


@functools.lru_cache(maxsize=2)
def _public(secret):
    return offline.public(secret)


def _opens(dev, codes):
    """one of these codes opens the app on this number («maj» = files only)"""
    return any(o != "maj" for o in _bought(dev, codes).values())


class _Moved:
    """old number -> the new number of the phone it went to (memory of the server)"""
    def __init__(self):
        self.lock, self.to = threading.Lock(), {}

    def move(self, old, new):
        with self.lock:
            return self.to.setdefault(old, new) == new


@st.cache_resource(show_spinner=False)
def _moved():
    return _Moved()


def _old_ok(old, code):
    """An old random number with its code, while the phones are being moved to their keys."""
    if offline.ON or not old or not _opens(old, code):
        return False
    try:
        if st.secrets["ACTIVATION_OLD_NUMBERS"] == "always":      # trial site only (tools/build_trial.py)
            return True
    except Exception:
        pass
    return datetime.date.today() <= OLD_UNTIL and not phonekey.from_key(norm(old))


def _open_with(a, code):
    """Keeps this code if it belongs to this phone, with those it had, and opens the app if one of them does;
    True = the code was right; the reason is in a["why"] otherwise."""
    a["why"] = ""
    new = _bought(a["dev"], code) if a["key"] else {}
    if a["key"]:
        if new:
            a["code"] = "".join(dict.fromkeys(list(_bought(a["dev"], a["code"])) + list(new)))
            a["ok"] = _opens(a["dev"], a["code"])
            return True
        elif offline.ON:
            pass
        elif _old_ok(a["old"], code):
            if _moved().move(norm(a["old"]), a["dev"]):      # the app only: files need a code made for the new number
                a["code"], a["ok"] = make_code(_secret(), a["dev"]), True
                return True
            else:
                a["why"] = "used"
        elif _bought(a["old"], code):
            a["why"] = "other" if phonekey.from_key(a["old"]) else "old"
    elif _old_ok(a["dev"], code):
        a["code"], a["ok"] = norm(code), True
        return True
    elif _bought(a["dev"], code):
        a["why"] = "nokey"
    return False


def device():
    return _state()["dev"]


def owns(part):
    """this phone paid an offer that holds these files («1as», «2as», «3as», «maj»). Only a phone that proved its key:
    an old number can be copied, its files would go to everybody."""
    if not enabled():
        return False
    a = _state()
    return bool(a["key"]) and any(part in OFFERS[o] for o in _bought(a["dev"], a["code"]).values())


WHY = {"used": "هذا الكود انتقل إلى هاتف آخر. الكود يعمل على هاتف واحد فقط.",
       "old": "تغيّر رقم جهازك بعد تحديث الحماية. أرسل رقمك الجديد (تجده في «فعّل التطبيق») إلى الأستاذ مع رقمك القديم ليعطيك كوده الجديد.",
       "other": "هذا الكود يخص هاتفًا آخر، والكود يعمل على هاتف واحد فقط.",
       "wrong": "الكود غير صحيح. تأكد منه، وتأكد أن رقم الجهاز الذي أرسلته هو الرقم الظاهر هنا.",
       "net": "لم نصل إلى الإنترنت. يُفحص الكود مرة واحدة فقط: شغّل الإنترنت دقيقة، ثم اضغط «تفعيل» من جديد. بعدها يعمل التطبيق دون إنترنت.",
       "nokey": "هذا المتصفح لا يسمح بحفظ مفتاح التفعيل. حدّث المتصفح (Chrome أو Safari) أو اخرج من وضع التصفح الخفي، ثم أعد فتح التطبيق."}


def _passes(a):
    """for the app without internet: the passes of what this phone paid, for its own number, or for the number («to») of the
    new app on the same phone (a subscriber of before does not write his code again; until OLD_UNTIL, one new number)"""
    if offline.ON or not a["key"]:
        return ""
    paid = dict.fromkeys(_bought(a["dev"], a["code"]).values())
    if a["to"] and paid and (datetime.date.today() > OLD_UNTIL or not _moved().move("to|" + a["dev"], a["to"])):
        return ""
    return "".join(offline.make(_secret(), a["to"] or a["dev"], o) for o in paid)


def _any_files(a):
    return a["key"] and any(OFFERS[o] for o in _bought(a["dev"], a["code"]).values())


def _from_server(a, got):
    """inside the app without internet: what the server said about the code (True = draw the page again)"""
    if not offline.ON or not isinstance(got, dict) or not got.get("n") or got["n"] == a["seen"]:
        return False
    a["seen"], a["ask"] = got["n"], ""
    if got.get("pass"):
        st.session_state.act_new = _open_with(a, str(got["pass"])[:2000])
        if st.session_state.act_new:
            st.session_state.lib_mine, st.session_state.lib_mag = st.session_state.get("act_open") == "files" and _any_files(a), None
            st.session_state.act_open = False
            return True
    a["why"] = "net" if got.get("net") else "wrong"
    return True


def ask_server(what, code=""):
    """the app without internet opens the page of the site: «code» to check it, «files» to download them, «move» for a
    subscriber of the app of before on this phone (gate/index.html and the Android program do it)"""
    _state()["ask"] = f"{what}|{norm(code)}|{secrets.token_hex(4)}"


def _receive(got):
    """The answer of the phone: its number, its code, and the question signed with its key.
    True when the phone has something new to keep (it was moved to its new number)."""
    a = _state()
    if a["dev"] and _from_server(a, got):
        return True
    if a["dev"] or not isinstance(got, dict) or not got.get("dev"):
        return False
    a["play"], a["old"] = bool(got.get("play")), norm(got["dev"])[:8]
    pub = str(got.get("pub") or "")
    a["key"] = phonekey.signed(pub, str(got.get("sig") or ""), "graphical|" + a["nonce"])
    a["dev"] = phonekey.number(pub) if a["key"] else a["old"]
    a["free"] = trial.merge(_memory().get(a["dev"]) if a["key"] else {}, trial.read(got.get("free")))
    if got.get("code"):
        _open_with(a, got["code"])
    if got.get("app") or got.get("to"):      # opened by the app without internet, or for it
        to = norm(got.get("to"))
        a["to"] = to if phonekey.from_key(to) else ""
        a["pass"] = _passes(a) or "-"
        if got.get("page") == "files" and _any_files(a):
            st.session_state.nav, st.session_state.lib_mine, st.session_state.lib_mag = "lib", True, None
        return True
    return bool(a["code"]) and (a["dev"], a["code"]) != (a["old"], norm(got["code"]))


def sync():
    """Invisible component: reads what the phone remembers, and saves the code."""
    if not enabled():
        return
    a = _state()
    if a["pass"]:      # asked by the app without internet: again after a code entered on this page
        a["pass"] = _passes(a) or "-"
    st.markdown(CSS, unsafe_allow_html=True)
    with st.container(key="act_gate"):
        got = _gate(code=a["code"], dev=a["dev"] if a["code"] else "", app=a["ok"], nonce=a["nonce"],
                    free=trial.write(a["free"]), pas=a["pass"], ask=a["ask"], key="gate", default=None)
    if _receive(got):
        st.rerun()          # the component was drawn before the answer: draw it again with the number and code to save


def full():
    """the whole app is open (activated phone, or no activation set up)"""
    return not enabled() or _state()["ok"]


@st.cache_resource(show_spinner=False)
def _memory():
    return trial.Memory()


def open_for(lesson, ex):
    """this exercise is shown in full: subscriber, ready example, or one of the free solutions of the phone"""
    return full() or bool(trial.why_open(_state()["free"], lesson, ex))


def use(lesson, ex):
    """the pupil opens the exercise with a free solution (callback of the button: before the page is drawn again)"""
    a = _state()
    if trial.left(a["free"], lesson) and not trial.why_open(a["free"], lesson, ex):
        a["free"] = trial.merge(a["free"], {lesson: [ex]})
        if a["key"]:
            _memory().put(a["dev"], a["free"])


def tag(lesson, ex):
    """above a solution opened without subscription: why it is open"""
    if full():
        return
    n = trial.left(_state()["free"], lesson)
    more = " · " + LEFT[lesson][n] if n else ""
    st.markdown("<div class='act-ok'>" + ("🔓 مثال مفتوح دائمًا" if trial.why_open(_state()["free"], lesson, ex) == "example" else "🎁 حل مجاني لك، يبقى مفتوحًا") + more + "</div>",
                unsafe_allow_html=True)


_LESSON = ("انتهى الحل المجاني لتمرينك في هذا الدرس", "لك حل كامل مجاني لتمرين من عندك في هذا الدرس")
LEFT = {k: _LESSON for k in trial.LIMIT} | {"fn": ("انتهت الدراسات المجانية لدوالك", "بقيت لك دراسة كاملة مجانية لدالة من عندك",
                                                   "بقيت لك دراستان كاملتان مجانًا لدالتين من عندك", "لك 3 دراسات كاملة مجانية لدوال من عندك")}


def offer(lesson, ex, title, free):
    """under the free part: the button of the free solution, or what the subscription opens"""
    if waiting():
        return
    n = trial.left(_state()["free"], lesson)
    if not n:
        card(title, f"{LEFT[lesson][0]}، و{free}")
        return
    st.markdown(f"<div class='act-card'><h3>🎁 {title}</h3>{LEFT[lesson][n]}. اضغط الزر لتفتحه لهذا التمرين، والرجوع إليه لا يُحسب.</div>", unsafe_allow_html=True)
    st.button("🎁 افتح الحل الكامل", key="act_free", type="primary", width="stretch", on_click=use, args=(lesson, ex))


def waiting():
    """first run: the phone has not answered yet (an activated pupil must not see the locked card flash)"""
    return enabled() and not _state()["dev"]


def _offers():
    """(id, title, what is inside, price): the app alone, one offer per level, all the magazines, and everything"""
    import library
    cat = library.catalog()
    if not cat:
        return []
    out = [("app", "التطبيق وحده", "كل ميزات التطبيق، دون الملفات", cat["prices"]["app"])]
    out += [(lv["id"], f"التطبيق + {lv['name']}", f"كل ميزات التطبيق مع كل ملفات {lv['name']}" + ("، تحمّلها من هنا مباشرة" if _files() else ""), lv["price"]) for lv in cat.get("levels", [])]
    if cat["prices"].get("maj"):      # all the magazines, files only (teacher 2026-12-23: «اشتراك خاص بجميع المجلات بسعر 2000»)
        how = "تحمّلها من هنا مباشرة" if _files() else "ملفات فقط"
        out.append(("maj", "كل المجلات", f"{len(library.magazines())} مجلة لدروس الثالثة ثانوي، كل الشعب. {how}، دون كود التطبيق", cat["prices"]["maj"]))
    out.append(("all", "التطبيق + كل المستويات + المجلات", "كل ميزات التطبيق مع ملفات المستويات الثلاثة ومجلات البكالوريا",
                cat["prices"]["all"]))
    return out


def _files():
    """the files can be downloaded in the app (downloads.py)"""
    import downloads
    return downloads.enabled()


def _page():
    """The offers, how to order, and the box for the code; «تفعيل التطبيق» = the device number and the code box only."""
    import library
    a = _state()
    files = st.session_state.get("act_open") == "files"      # from the library: the code of the files
    only = a["play"] or files or st.session_state.get("act_open") == "code"
    st.markdown(library.PAGE_CSS, unsafe_allow_html=True)
    if st.button("➡️ رجوع إلى التطبيق", key="act_close", width="stretch"):
        st.session_state.act_open = False
        st.rerun()
    if files:
        st.markdown("<div class='act-card'><h3>🔑 كود الملفات</h3>كود يفتح تحميل ملفاتك على هذا الجهاز: يرسله لك الأستاذ بعد أن ترسل له رقم جهازك."
                    "</div>", unsafe_allow_html=True)
    elif only:
        st.markdown("<div class='act-card'><h3>🔑 تفعيل التطبيق</h3>الكود خاص بهذا الجهاز: يرسله لك الأستاذ بعد أن ترسل له رقم جهازك الظاهر هنا.</div>",
                    unsafe_allow_html=True)
    else:
        st.markdown("<div class='act-card'><h3>⭐ الاشتراك في التطبيق</h3>دفعة واحدة، وكود يفتح كل المميزات على هذا الجهاز:" + WHAT + "</div>",
                    unsafe_allow_html=True)
    msg = None
    if not only:      # Google Play: no price and no purchase link outside its own payment system
        offers = _offers()
        st.markdown("<div class='act-step'>① اختر العرض:</div>", unsafe_allow_html=True)
        for oid, title, inside, price in offers:
            on = st.session_state.get("act_offer") == oid
            with st.container(key=f"act_card_{oid}"):
                st.markdown(
                    f"<div class='act-offer{' on' if on else ''}{' best' if oid == 'all' else ''}'>"
                    + ("<div class='rib'>🔥 الأوفر</div>" if oid == "all" else "")
                    + f"<div class='dot'>✓</div><div class='txt'><div class='t'>{title}</div><div class='s'>{inside}</div></div>"
                    f"<div class='p'>{price}<small>دج</small></div></div>", unsafe_allow_html=True)
                if st.button(f"{title}: {price} دج", key=f"act_of_{oid}", width="stretch"):
                    st.session_state.act_offer = oid
                    st.rerun()
        pick = next((o for o in offers if o[0] == st.session_state.get("act_offer")), None)
        if pick and pick[0] == "maj" and not _files():      # sent by hand: no code to make, so no device number
            msg = library.magazines_msg()
        elif pick:
            msg = (f"السلام عليكم أستاذ سوايسية هشام، أريد الاشتراك في عرض «{pick[1]}» ({pick[3]} دج). "
                   f"رقم جهازي: {dash(a['dev'])}")
    st.markdown(f"<div class='act-step'>{'① ' if only else '② '}رقم جهازك:</div>", unsafe_allow_html=True)
    with st.container(key="act_dev"):
        st.code(dash(a["dev"]) or "…", language=None)
    if not only:
        st.markdown("<div class='act-step'>③ أرسل الطلب إلى الأستاذ:</div>", unsafe_allow_html=True)
        if msg:
            library.order_buttons(msg)
        else:
            st.info("اختر عرضًا أولًا، ثم تظهر هنا أزرار الإرسال والرسالة جاهزة.")
    with st.container(key="act_box"), st.form("act_form", border=False):
        typed = st.text_input("② أدخل الكود:" if files else "② أدخل كود التفعيل:" if only else "🔑 وصلك الكود؟ أدخله هنا:", placeholder="XXXX-XXXX", max_chars=2000 if offline.ON else 20)
        go = st.form_submit_button("تفعيل", type="primary", width="stretch")
        if offline.ON:
            st.markdown("<div class='act-net'>📶 شغّل الإنترنت لحظة عند إدخال الكود (مرة واحدة فقط)، ثم يعمل التطبيق دائمًا دون إنترنت.</div>", unsafe_allow_html=True)
    if a["why"] in ("net", "wrong") and not go:
        st.error(WHY[a["why"]])
    if offline.ON and not files and datetime.date.today() <= OLD_UNTIL:
        st.button("♻️ كنت مشتركًا في هذا الهاتف؟ انقل اشتراكك", key="act_move", width="stretch", on_click=ask_server, args=("move",))
    if go:
        a["why"] = ""
        if offline.ON and len(norm(typed)) == 8:      # the short code: checked by the server, in _from_server
            ask_server("code", typed)
            st.rerun()
        right = _open_with(a, typed)
        if right and files and not (a["key"] and any(OFFERS[o] for o in _bought(a["dev"], typed).values())):
            st.error("هذا الكود يفتح التطبيق، ولا يشمل الملفات. اطلب من الأستاذ كود الملفات." if a["key"] else WHY["nokey"])
            return
        if right:
            st.session_state.lib_mine, st.session_state.lib_mag = files, None      # from the library: back to it, on «ملفاتي»
            st.session_state.act_new, st.session_state.act_open = True, False
            st.rerun()
        st.error(WHY.get(a["why"]) or "الكود غير صحيح. تأكد منه، وتأكد أن رقم الجهاز الذي أرسلته هو الرقم الظاهر هنا.")


def render():
    """Moving «الاشتراك» button at the top of the app, and its page (call before library.render)."""
    if not enabled() or waiting():
        return
    if st.session_state.get("act_open") == "files":      # also for a phone whose app is open: it bought files later
        _page()
        st.stop()
    import library
    mine = library._mine() if st.session_state.get("act_new") else []
    if mine:
        st.success("✅ ملفاتك مفتوحة لك الآن: " + "، ".join(n for _, n in mine) + ". تجدها في المكتبة ← ملفاتي.")
        if not _state()["ok"]:
            st.session_state.act_new = False
    if _state()["ok"]:
        if st.session_state.pop("act_new", False):
            st.success("✅ تم تفعيل التطبيق على هذا الجهاز. كل شيء مفتوح لك الآن.")
        st.markdown("<div class='act-ok'>✅ النسخة الكاملة مفعّلة</div>", unsafe_allow_html=True)
        return
    if _state()["why"] and _state()["why"] not in ("net", "wrong") and not st.session_state.get("act_open"):
        st.warning(WHY[_state()["why"]])
    if st.session_state.get("act_open"):
        _page()
        st.stop()
    if st.button("🔑 تفعيل التطبيق" if _state()["play"] else "⭐ الاشتراك", key="act_sub", width="stretch"):
        st.session_state.act_open, st.session_state.lib_open = "code" if _state()["play"] else "sub", False
        st.rerun()
    if not _state()["play"] and st.button("🔑 لديك كود؟ فعّل التطبيق", key="act_code", width="stretch"):
        st.session_state.act_open, st.session_state.lib_open = "code", False
        st.rerun()


def card(title="الدراسة الكاملة لهذه الدالة", free="الرسم مجاني"):
    """Under the free part: what the code opens."""
    st.markdown(f"<div class='act-card'><h3>🔒 {title}</h3>{free}. بالاشتراك يفتح لك:" + WHAT + "</div>", unsafe_allow_html=True)
    if st.button("🔑 تفعيل التطبيق" if _state()["play"] else "⭐ اشترك الآن", key="act_sub2", width="stretch"):
        st.session_state.act_open = "code" if _state()["play"] else "sub"
        st.rerun()
    if not _state()["play"] and st.button("🔑 لديك كود؟ فعّل التطبيق", key="act_code2", width="stretch"):
        st.session_state.act_open = "code"
        st.rerun()
