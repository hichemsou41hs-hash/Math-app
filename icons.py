# -*- coding: utf-8 -*-
"""3D icons of the lessons (teacher 2026-12-16: «أيقونة لكل وحدة تكون احترافية», dominoes falling one after the other for the sequences).
Made in Blender: design/icons3d/icons3d.py renders them, pack.py writes icons/*.webp. Never an emoji."""
import base64
import functools
import os

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons")


@functools.lru_cache(maxsize=None)
def uri(name):
    with open(os.path.join(DIR, name + ".webp"), "rb") as f:
        return "data:image/webp;base64," + base64.b64encode(f.read()).decode()


def img(name, height=76):
    """the icon above a title"""
    return f"<img class='ls-ico' src='{uri(name)}' alt='' style='height:{height}px;width:auto;display:block;margin:0 auto 2px'>"


def css(sel, name, height=58):
    """the icon at the top of a button (st-key-…); the still picture for people who ask for less motion"""
    r = f"{sel} button[kind]::before {{ content: ''; display: block; flex: 0 0 {height}px; width: 100%; height: {height}px; background: center / contain no-repeat url({uri(name)}); }}"
    return r + (f" @media (prefers-reduced-motion: reduce) {{ {sel} button[kind]::before {{ background-image: url({uri(name + '_still')}); }} }}" if os.path.exists(os.path.join(DIR, name + "_still.webp")) else "")
