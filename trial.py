"""What an unsubscribed pupil sees in full (teacher 2026-12-23).

- ready examples: always open (3 functions; in each lesson the first example of each kind of exercise): the quality of the
  solution is shown, but nobody's homework is solved by it;
- the pupil's own exercises: 3 functions, and 1 exercise in each lesson, opened only when the pupil presses the button.
No number of days: installing the app again gives little. The exercises opened are kept by the phone (gate/) and, while
the server runs, by the server for the number of the phone. The same exercise again is not counted.
Files and photos are for subscribers; one sample PDF: the study of the first example."""
import hashlib
import json
import threading

LIMIT = {"fn": 3, "suites": 1, "integ": 1, "proba": 1, "arith": 1, "cplx": 1, "space": 1}
# (name, f, line): the first one is the function shown when the app opens
FUNCTIONS = [("أسية", "x+1+x*e^(-2*x)", "m"), ("لوغاريتمية", "x-ln(x)/x", "m"), ("ناطقة", "(x^2-x+1)/(x-1)", "m")]


def _plain(d):
    """the same exercise typed again gives the same text: 3/4 x+1 and (3)/(4)*x+1 (brackets, spaces and × left out); the examples
    of the sequences write x where the keyboard writes u_n"""
    return "".join(c for c in d if c not in " ()*{}").replace("u_n", "x") if isinstance(d, str) else [_plain(i) for i in d] if isinstance(d, (tuple, list)) else str(d)


def ident(*data):
    """short name of an exercise (its data only, never the way of showing it)"""
    return hashlib.sha256(json.dumps(_plain(data)).encode()).hexdigest()[:10]


def function(f):
    return ident("fn", f)


# exercises of the lessons: the data of the first example of each kind, as the page gives them (tests/test_trial.py checks them)
_FIRST = [
    ("suites", "rec", ("3/4 x+1", "1", 0)), ("suites", "pair", ("4x/(x+2)", "4", 0, "(u_n-2)/u_n")), ("suites", "exp", ("3(1/2)^n+2",)),
    ("suites", "known", ("a", 0, "5", None, None, "3", 0)), ("suites", "sys", ("g", "u_1+2u_2+u_3=32", "u_1*u_2*u_3=216", 1, "inc")),
    ("integ", "prim", ("ln(x)", "", "3", "0")), ("integ", "int", ("x ln(x)", "", "1", "e")), ("integ", "area", ("x^2+2x-4x ln(x)", "", "1", "e")),
    ("integ", "check", ("(a x^2+b x+c)e^(-x)", "(x^2+3x+2)e^(-x)", "", "")),
    ("proba", "urn", ("ball", (("", "1×2 2×4 3×3"),), 3, "sim")),
    ("proba", "tree", ("ball", (("2/5", (("R", "2"), ("V", "3")), 2, "sim", "R"), ("3/5", (("R", "3"), ("V", "3")), 2, "sim", "V")), (("R", "back1"), ("V", "to2")))),
    ("proba", "cond", ("t2", (("p1", "0,35"), ("q1", "0,45"), ("p2", ""), ("q2", "0,6"), ("pb", "")), False)),
    ("proba", "law", ("1 2 3", "1/10 a 2a")), ("proba", "count", ("c", 7, 2)),
    ("arith", "eq", ("13", "-2", "35")), ("arith", "pow", ("4^n", "7")), ("arith", "cong", ("eq", "7x", "4", "18")), ("arith", "two", ("2016", "1980")),
    ("arith", "conv", ("197", "10", "12")),
    ("cplx", "form", "(1+isqrt(3))/(1+i)"), ("cplx", "eq", ("(iz+4)(z^2-4z+16)", "0", "")), ("cplx", "tri", ("2i", "-sqrt(3)+i", "-sqrt(3)-i")),
    ("cplx", "mod", ("abs(iz+sqrt(3)-i)", "abs(z-1+isqrt(3))")), ("cplx", "ab", ("1+isqrt(3)", "sqrt(3)-isqrt(3)", "2+i")),
    ("space", "tri", ("2;1;0", "1;2;2", "3;3;1")), ("space", "two", ("2;1;-1", "1;-1;3", "-3/2;-2;1")), ("space", "lp", ("1+t;1-2t;4+7t", "2x+y-3=0")),
    ("space", "ptp", ("1;-1;2", "x-y+z+2=0")), ("space", "med", ("2;1;-1", "1;-1;3")),
]
EXAMPLES = {"fn": {function(f) for _, f, _ in FUNCTIONS}} | {k: {ident(*e) for e in _FIRST if e[0] == k} for k in LIMIT if k != "fn"}


def read(text):
    """what the phone kept -> {lesson: [exercises]}; anything strange is left out, never more than the limit"""
    try:
        got = json.loads(str(text or "")[:4000])
        return {k: [str(i)[:10] for i in got[k]][:n] for k, n in LIMIT.items() if isinstance(got.get(k), list) and got[k]}
    except Exception:
        return {}


def write(used):
    return json.dumps(used, separators=(",", ":"), sort_keys=True) if used else ""


def merge(*parts):
    out = {}
    for p in parts:
        for k, L in (p or {}).items():
            for i in L:
                if i not in out.setdefault(k, []) and len(out[k]) < LIMIT[k]:
                    out[k].append(i)
    return out


def left(used, lesson):
    return max(0, LIMIT[lesson] - len(used.get(lesson, [])))


def why_open(used, lesson, ex):
    """"example", "free" or "" (closed)"""
    return "example" if ex in EXAMPLES.get(lesson, ()) else "free" if ex in used.get(lesson, []) else ""


class Memory:
    """number of the phone -> exercises opened: clearing only the page's notes does not give new ones"""
    MAX = 20000

    def __init__(self):
        self.lock, self.of = threading.Lock(), {}

    def get(self, dev):
        with self.lock:
            return merge(self.of.get(dev))

    def put(self, dev, used):
        with self.lock:
            if dev not in self.of and len(self.of) >= self.MAX:
                self.of.pop(next(iter(self.of)))
            self.of[dev] = merge(self.of.get(dev), used)
