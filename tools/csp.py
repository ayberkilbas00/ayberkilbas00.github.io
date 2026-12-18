"""Sitedeki HTML dosyalarının CSP etiketindeki script-src özetlerini günceller.

Satır içi bir betik her değiştiğinde çalıştır:  python tools/csp.py
Updates the script-src hashes in each page's CSP meta tag. Run it after editing any inline script.
"""
import base64
import hashlib
import pathlib
import re
import sys

root = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent
SCRIPT = re.compile(r"<script(\s[^>]*)?>(.*?)</script>", re.S)
META = re.compile(r'(<meta http-equiv="Content-Security-Policy" content="[^"]*?script-src )([^;"]*)')

for f in sorted(root.rglob("*.html")):
    rel = f.relative_to(root)
    if any(p.startswith(("_", ".")) for p in rel.parts) or rel.parts[0] == "tools":
        continue
    s = f.read_text(encoding="utf-8")
    if "\r" in s:
        sys.exit(f"{rel}: CRLF satır sonu var, LF olmalı / has CRLF line endings, needs LF")
    hashes = []
    for m in SCRIPT.finditer(s):
        attrs = m.group(1) or ""
        if "src=" in attrs or "application/ld+json" in attrs:
            continue
        digest = base64.b64encode(hashlib.sha256(m.group(2).encode("utf-8")).digest()).decode()
        hashes.append(f"'sha256-{digest}'")
    if not META.search(s):
        print(f"{rel}: CSP yok, atlandı / no CSP, skipped")
        continue
    new = META.sub(lambda m: m.group(1) + (" ".join(hashes) or "'none'"), s, count=1)
    if new != s:
        f.write_text(new, encoding="utf-8", newline="\n")
    print(f"{rel}: {len(hashes)} betik / scripts")
