"""Sitedeki HTML dosyalarının CSP etiketindeki script-src özetlerini günceller.

Satır içi bir betik her değiştiğinde çalıştır:  python tools/csp.py
Updates the script-src hashes in each page's CSP meta tag. Run it after editing any inline script.
--check: hiçbir şeyi değiştirmez, özetler güncel değilse 1 ile çıkar / changes nothing, exits 1 if a hash is stale.
"""
import base64
import hashlib
import pathlib
import re
import sys

args = [a for a in sys.argv[1:] if a != "--check"]
check = "--check" in sys.argv[1:]
stale = 0
root = pathlib.Path(args[0]) if args else pathlib.Path(__file__).resolve().parent.parent
SCRIPT = re.compile(r"<script(\s[^>]*)?>(.*?)</script>", re.S)
META = re.compile(r'(<meta http-equiv="Content-Security-Policy" content="[^"]*?script-src )([^;"]*)')

for f in sorted(root.rglob("*.html")):
    rel = f.relative_to(root)
    if any(p.startswith(("_", ".")) for p in rel.parts) or rel.parts[0] == "tools":
        continue
    raw = f.read_bytes()
    crlf = b"\r\n" in raw
    # Tarayıcı HTML'i okurken CRLF'yi LF'ye çevirir; özetler de LF metin üzerinden hesaplanır.
    # Windows'ta git (core.autocrlf) dosyaları CRLF açabilir; araç iki durumda da doğru çalışır.
    # Browsers turn CRLF into LF while parsing HTML, so hashes use LF text; CRLF checkouts work too.
    s = raw.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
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
    if new != s and check:
        stale += 1
        print(f"::error file={rel.as_posix()}::CSP özetleri güncel değil, python tools/csp.py çalıştır / stale CSP hashes, run python tools/csp.py")
        continue
    if new != s:
        f.write_bytes((new.replace("\n", "\r\n") if crlf else new).encode("utf-8"))
    print(f"{rel}: {len(hashes)} betik / scripts")

if stale:
    sys.exit(1)
