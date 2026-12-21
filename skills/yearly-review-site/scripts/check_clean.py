#!/usr/bin/env python3
"""Fail if this skill's files contain personal or internal data: emails, non-example URLs, internal hosts."""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
BAD_HOST = re.compile(r"(amazon\.(com|dev|work)|a2z\.com|aws\.dev|corp\.|internal\.|\.amazon)", re.I)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
URL = re.compile(r"https?://[^\s\"'<>)\\]+")
ALLOWED_URL_HOSTS = ("example.com", "www.w3.org")
bad = []
for f in ROOT.rglob("*"):
    if not f.is_file() or f.name == "check_clean.py" or f.suffix not in {".html", ".json", ".md", ".py", ".txt"}:
        continue
    text = f.read_text(errors="ignore")
    for m in EMAIL.finditer(text):
        bad.append((f, "email", m.group(0)))
    for m in URL.finditer(text):
        u = m.group(0)
        host = re.sub(r"^https?://", "", u).split("/")[0]
        if not host.endswith(ALLOWED_URL_HOSTS) and "{{" not in u:
            bad.append((f, "url", u[:80]))
    for m in BAD_HOST.finditer(text):
        bad.append((f, "internal host", m.group(0)))
for f, kind, v in bad:
    print("%s: %s: %s" % (f.relative_to(ROOT), kind, v))
sys.exit(1 if bad else 0)
