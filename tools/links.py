"""Sayfalardaki dış bağlantıları ve canlı sitenin temel adreslerini denetler; kırık bağlantı varsa 1 ile çıkar.

Checks the external links on the site's pages and the key addresses of the live site; exits 1 on a
broken link. Some sites (LinkedIn, for example) block automated requests: that counts as a warning.
Bazı siteler (LinkedIn gibi) otomatik istekleri engeller; bu hata değil, uyarı sayılır.
Kullanım / usage:  python tools/links.py [kök klasör / root folder]
"""
import os
import pathlib
import sys
import time
import urllib.error
import urllib.request
from html.parser import HTMLParser

root = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent
BASE = "https://ayberkilbas00.github.io"
# Aynı adres altındaki başka depoların siteleri / sites of other repositories under the same address
PROJECTS = ("/atoyle-2914/",)
LIVE = ["/", "/simdi/", "/tesekkurler/", "/yazilar/bu-site-nasil-korunuyor/", "/.well-known/security.txt",
        "/sitemap.xml", "/feed.xml", "/sw.js"]
BLOCKED = {401, 403, 405, 429, 999}
UA = "Mozilla/5.0 (compatible; link-check)"
CI = os.environ.get("GITHUB_ACTIONS") == "true"
errors = warnings = 0


def note(level, msg):
    global errors, warnings
    if level == "error":
        errors += 1
    else:
        warnings += 1
    print(f"::{level}::{msg}" if CI else f"{level.upper()}: {msg}")


class Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.urls = set()

    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if k in ("href", "src") and v and v.startswith(("http://", "https://")):
                self.urls.add(v.split("#")[0])


def status(url):
    last = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*;q=0.8"})
            with urllib.request.urlopen(req, timeout=25) as r:
                return r.status
        except urllib.error.HTTPError as e:
            if e.code < 500 and e.code != 429:
                return e.code
            last = e.code
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            last = str(getattr(e, "reason", e))
        time.sleep(4 * (attempt + 1))
    return last


found = {}
for f in sorted(root.rglob("*.html")):
    rel = f.relative_to(root)
    if any(p.startswith(("_", ".")) for p in rel.parts) or rel.parts[0] == "tools":
        continue
    parser = Links()
    parser.feed(f.read_text(encoding="utf-8"))
    for u in parser.urls:
        if u.startswith(BASE) and not u[len(BASE):].startswith(PROJECTS):
            continue  # sitenin kendi adresleri check.py'de / the site's own URLs are covered by check.py
        found.setdefault(u, []).append(rel.as_posix())

for u, where in sorted(found.items()):
    s = status(u)
    if isinstance(s, int) and 200 <= s < 400:
        print(f"ok {s} {u}")
    elif s in BLOCKED:
        note("warning", f"{u}: {s}, otomatik istek engellenmiş olabilir / automated requests may be blocked ({', '.join(where)})")
    elif (isinstance(s, int) and s >= 500) or (isinstance(s, str) and "timed out" in s):
        note("warning", f"{u}: {s}, sunucu şu an yanıt vermiyor / the server isn't answering right now ({', '.join(where)})")
    else:
        note("error", f"{u}: {s} ({', '.join(where)})")

for path in LIVE:
    s = status(BASE + path)
    if s == 200:
        print(f"ok canlı / live {path}")
    else:
        note("error", f"canlı site / live site {path}: {s}")

print(f"{len(found)} dış bağlantı / external links, {len(LIVE)} canlı adres / live URLs, "
      f"{errors} hata / errors, {warnings} uyarı / warnings")
sys.exit(1 if errors else 0)
