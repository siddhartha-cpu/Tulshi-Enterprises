#!/usr/bin/env python3
"""Point every page at the client's own domain.

Usage (from the project folder):  python3 dev-tools/switch-domain.py www.example.com

Replaces https://tulshienterprises.netlify.app (or the previous domain given with --from)
in canonical links, Open Graph tags, structured data, the sitemap, robots.txt, llms.txt
and security.txt. Then redeploy. Netlify sends visitors of the old address to the new one
once the new domain is set as the primary domain.
"""
import pathlib, sys, argparse

ap = argparse.ArgumentParser()
ap.add_argument("domain", help="new domain, e.g. www.tulshienterprises.com")
ap.add_argument("--from", dest="old", default="tulshienterprises.netlify.app")
a = ap.parse_args()
new = a.domain.strip().removeprefix("https://").removeprefix("http://").rstrip("/")
old = a.old.strip().removeprefix("https://").removeprefix("http://").rstrip("/")
root = pathlib.Path(__file__).resolve().parent.parent
skip = {"node_modules", ".git", ".netlify", "dist", "dev-tools"}
exts = {".html", ".xml", ".txt", ".json", ".webmanifest", ".js", ".mjs", ".md"}
total = 0
for p in root.rglob("*"):
    if p.is_dir() or any(part in skip for part in p.relative_to(root).parts) or p.suffix not in exts:
        continue
    s = p.read_text(encoding="utf-8", errors="strict")
    n = s.count("https://" + old) + s.count("http://" + old)
    if n:
        s = s.replace("http://" + old, "https://" + new).replace("https://" + old, "https://" + new)
        p.write_text(s, encoding="utf-8")
        total += n
        print(f"{n:4d}  {p.relative_to(root)}")
print(f"Done: {total} links now point to https://{new}")
