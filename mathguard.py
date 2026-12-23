# -*- coding: utf-8 -*-
"""Is it safe to compute what the pupil typed?  Asked BEFORE SymPy computes anything.

Python computes a power of two whole numbers in one step that nothing can interrupt (no time limit, no thread kill): one
«((9^999)^999)^999» freezes the server for every pupil.  So the text is turned into its syntax tree only, and an upper bound
of the size of each number is computed from the bottom up with logarithms: the big number itself is never built."""
import ast
import math

from sympy.parsing.sympy_parser import standard_transformations, stringify_expr

MAX_DIGITS = 300        # digits of a number (a float stops at 10^308)
MAX_EXP = 1000          # a numeric exponent
MAX_DEGREE = 60         # (x+1)^60: beyond, the study (derivative, expansion, roots) takes minutes
MSG = "الأس كبير جداً"


class TooBig(ValueError):
    """message for the pupil"""


_G = {}


def _globals():
    if not _G:
        exec("from sympy import *", _G)
    return _G


class _S:
    """digits: bound of the number of digits of the coefficients · val: the value when it is a number, else None ·
    deg: bound of the degree · mono: a single term (its powers cost nothing)"""
    __slots__ = ("digits", "val", "deg", "mono")

    def __init__(self, digits=0.0, val=None, deg=0.0, mono=True):
        if digits > MAX_DIGITS or (deg > MAX_DEGREE and not mono) or deg > MAX_EXP:
            raise TooBig(MSG)
        self.digits, self.val, self.deg, self.mono = digits, val, deg, mono


def _num(v):
    try:
        return _S(math.log10(abs(v)) if abs(v) > 1 else 0.0, float(v))
    except OverflowError:
        raise TooBig(MSG)


def _calc(f, *a):
    """f(*a), nan when it is not defined: SymPy will say so itself"""
    if any(v is None for v in a):
        return None
    try:
        return f(*a)
    except OverflowError:
        raise TooBig(MSG)
    except (ValueError, ZeroDivisionError, TypeError):
        return math.nan


def _power(a, b):
    if b.val is None:                                            # 3^x, x^x
        return _S(max(a.digits, b.digits), None, a.deg + b.deg, a.mono)
    k = abs(b.val)
    if not k <= MAX_EXP:                                         # nan too
        raise TooBig(MSG)
    v = _calc(lambda p, q: p ** q, a.val, b.val)
    return _S(a.digits * k, v, a.deg * k, a.mono)


_CALC = {"exp": math.exp, "sqrt": lambda v: v ** 0.5, "cbrt": lambda v: v ** (1 / 3), "ln": math.log, "log": math.log, "Abs": abs, "abs": abs,
         "cos": math.cos, "sin": math.sin, "tan": math.tan, "asin": math.asin, "acos": math.acos, "atan": math.atan,
         "sign": lambda v: (v > 0) - (v < 0)}


def _call(nd, names):
    f = nd.func.id if isinstance(nd.func, ast.Name) else ""
    if f in ("Integer", "Float", "Rational", "Number") and nd.args and all(isinstance(a, ast.Constant) for a in nd.args):
        try:
            v = [float(a.value) for a in nd.args]
        except (ValueError, OverflowError):
            raise TooBig(MSG)
        return _num(v[0] / v[1] if f == "Rational" and len(v) == 2 and v[1] else v[0])
    if f in ("Symbol", "Function") or not nd.args:
        return _S(deg=1.0)
    a = [_walk(q, names) for q in nd.args]
    if f in _CALC and len(a) == 1:
        v = _calc(_CALC[f], a[0].val)
        return _S(a[0].digits, v, a[0].deg and max(1.0, a[0].deg if f in ("Abs", "abs") else 1.0))
    if f in ("factorial", "factorial2", "binomial", "gamma"):
        raise TooBig(MSG)
    return _S(max(q.digits for q in a), None, max(q.deg for q in a) or 1.0, False)


def _walk(nd, names):
    if isinstance(nd, ast.Expression):
        return _walk(nd.body, names)
    if isinstance(nd, ast.Constant):
        return _num(nd.value) if isinstance(nd.value, (int, float)) else _S()
    if isinstance(nd, ast.Name):
        v = names.get(nd.id)
        try:
            v = float(v) if getattr(v, "is_number", False) else None
        except (TypeError, ValueError):
            v = None
        return _S(deg=1.0) if v is None else _S(0.0, v)
    if isinstance(nd, ast.UnaryOp):
        a = _walk(nd.operand, names)
        return _S(a.digits, None if a.val is None else -a.val, a.deg, a.mono) if isinstance(nd.op, ast.USub) else a
    if isinstance(nd, ast.BinOp):
        a, b = _walk(nd.left, names), _walk(nd.right, names)
        if isinstance(nd.op, ast.Pow):
            return _power(a, b)
        if isinstance(nd.op, (ast.Mult, ast.Div)):
            mul = isinstance(nd.op, ast.Mult)
            return _S(a.digits + b.digits, _calc(lambda p, q: p * q if mul else p / q, a.val, b.val), a.deg + b.deg, a.mono and b.mono)
        if isinstance(nd.op, (ast.Add, ast.Sub)):
            sg = 1 if isinstance(nd.op, ast.Add) else -1
            v = _calc(lambda p, q: p + sg * q, a.val, b.val)
            return _S(max(a.digits, b.digits) + 0.31, v, max(a.deg, b.deg), v is not None)
    if isinstance(nd, ast.Call):
        return _call(nd, names)
    subs = [_walk(q, names) for q in ast.iter_child_nodes(nd) if isinstance(q, ast.expr)]
    return _S(max((q.digits for q in subs), default=0.0), None, max((q.deg for q in subs), default=1.0), False)


def check(s, local_dict=None, global_dict=None, transformations=standard_transformations, evaluate=True):
    """raises TooBig when computing the text s would freeze the server (same arguments as SymPy's parse_expr)"""
    loc, glo = local_dict or {}, global_dict or _globals()
    try:
        tree = ast.parse(stringify_expr(str(s), dict(loc), glo, transformations).strip(), mode="eval")
    except Exception:
        return                      # a syntax error: parse_expr runs the same code and gives its usual message
    names = {"E": glo.get("E"), "pi": glo.get("pi"), **loc}
    _walk(tree, names)
