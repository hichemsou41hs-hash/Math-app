# -*- coding: utf-8 -*-
"""Shared by the pages whose exercise is written in words for the PDF: numbered questions (1, 2…) with their parts (أ, ب…), each section of the solution kept
under the question it answers."""
import re

from lessonpdf import LET


def listed(L):
    """«$a$، $b$ و $c$»"""
    L = list(L)
    return L[0] if len(L) == 1 else "، ".join(L[:-1]) + " و " + L[-1]


def find(rx, its, kinds=("text", "math", "result", "ok")):
    """first group of the first item that matches"""
    for k, c in its:
        m = re.search(rx, c) if k in kinds else None
        if m:
            return m[1]
    return None


class Quiz:
    def __init__(self):
        self.g, self.at, self.secs = [], [], []

    def add(self, sec, key, text=None, lead="", one=None):
        """sec answers the part «text» of the question «key» (text None: the same part as the section before).
        lead: sentence over the parts; one: the same sentence when the question has a single part"""
        self.secs.append(sec)
        if text is None:
            self.at.append(self.at[-1])
            return
        q = next((q for q in self.g if q[0] == key), None)
        if q is None:
            q = [key, lead, lead if one is None else one, []]
            self.g.append(q)
        if text not in q[3]:
            q[3].append(text)
        self.at.append((self.g.index(q), q[3].index(text)))

    def out(self, text):
        q = [(f"{one} {s[0]}".strip(), []) if len(s) == 1 else (lead, s) for _, lead, one, s in self.g]
        tags = [(str(i + 1) if len(self.g) > 1 or len(self.g[i][3]) > 1 else "") + (f"-{LET[j]}" if len(self.g[i][3]) > 1 else "") for i, j in self.at]
        return {"text": text, "q": [(a, b, 0) for a, b in q], "pre": [], "tags": tags, "sections": self.secs}
