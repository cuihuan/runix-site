#!/usr/bin/env python3
"""Remove password-walled example.runixcloud.io links from public product heroes.

Public product heroes should route cold prospects to open documentation,
public pricing catalogues or direct onboarding rather than a key-gated demo
host. Keeping this script as an idempotent cleanup pass ensures older markers
never return during check_idempotent.sh.
"""
import os
import pathlib
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

PAGES = ("router.html", "fs.html", "comic.html", "data.html")
START, END = "<!-- example-link -->", "<!-- /example-link -->"

changed = 0
for name in PAGES:
    path = pathlib.Path(name)
    if not path.exists():
        continue
    doc = path.read_text(encoding="utf-8")
    new = re.sub(r"[ \t]*" + re.escape(START) + r".*?" + re.escape(END) + r"\n?", "", doc, flags=re.S)
    if new != doc:
        path.write_text(new, encoding="utf-8")
        changed += 1
print(f"example links: removed from {changed} page(s)")
