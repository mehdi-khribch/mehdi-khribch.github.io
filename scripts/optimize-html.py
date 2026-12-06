#!/usr/bin/env python3
"""Post-render tweaks that make the pages appear sooner.

Quarto puts two blocking scripts in the head of every page with mathematics: a polyfill that modern browsers do
not need, and MathJax itself. Both hold back the first paint. This script drops the polyfill and loads MathJax
with the async attribute, on the pages that carry the progressive loader (_includes/progressive-mathjax.html).
A page that fails any step is left as rendered.

Usage: python3 scripts/optimize-html.py docs
"""
import pathlib
import re
import sys

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "docs")
# Quarto versions differ in the attributes they write (for instance defer=""), so match any script tag by its source.
polyfill = re.compile(r'[ \t]*<script\b[^>]*\bsrc="https://[^"]*polyfill[^"]*"[^>]*></script>\n?')
mathjax = re.compile(r'<script\b[^>]*\bsrc="(https://cdn\.jsdelivr\.net/npm/mathjax@[^"]+\.js)"[^>]*></script>')
marker = "MathJax.startup.defaultReady"

changed = skipped = 0
for path in sorted(root.rglob("*.html")):
    try:
        html = path.read_text(encoding="utf-8")
        if marker not in html or not mathjax.search(html):
            skipped += 1
            continue
        out = polyfill.sub("", html)
        out = mathjax.sub(r'<script async src="\1"></script>', out)
        if out != html:
            path.write_text(out, encoding="utf-8")
            changed += 1
    except Exception as err:  # leave the page as rendered
        print(f"skipped {path}: {err}")
print(f"optimize-html: {changed} pages changed, {skipped} left as rendered")
