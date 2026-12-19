"""Sitedeki bağlantıları, dosyaları ve veri dosyalarını denetler; sorun varsa 1 ile çıkar.

Checks internal links and anchors, referenced files, the sitemap, the feed, the manifest,
JSON-LD blocks, the service worker's file list and security.txt. Exits 1 on any problem.
Kullanım / usage:  python tools/check.py [kök klasör / root folder]
"""
import datetime
import json
import os
import pathlib
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin, urlsplit

# --expiry-error-days N: security.txt N günden kısa sürede doluyorsa hata ver (haftalık bakım için)
# --expiry-error-days N: fail when security.txt expires within N days (used by the weekly maintenance run)
argv = sys.argv[1:]
ERR_DAYS = 0
if "--expiry-error-days" in argv:
    i = argv.index("--expiry-error-days")
    ERR_DAYS = int(argv[i + 1])
    del argv[i:i + 2]
root = pathlib.Path(argv[0]) if argv else pathlib.Path(__file__).resolve().parent.parent
BASE = "https://ayberkilbas00.github.io"
# Aynı adres altındaki başka depoların siteleri / sites of other repositories under the same address
PROJECTS = ("/atoyle-2914/",)
CI = os.environ.get("GITHUB_ACTIONS") == "true"
problems = 0


def report(rel, msg, line=None, level="error"):
    global problems
    if level == "error":
        problems += 1
    if CI:
        loc = f" file={rel}" + (f",line={line}" if line else "")
        print(f"::{level}{loc}::{msg}")
    else:
        print(f"{level.upper()} {rel}" + (f":{line}" if line else "") + f": {msg}")


def skipped(rel):
    return any(p.startswith(("_", ".")) for p in rel.parts) or rel.parts[0] == "tools"


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids, self.refs, self.ld = [], [], []
        self.csp = self.title = self.lang = False
        self._ld = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        line = self.getpos()[0]
        if tag == "html":
            self.lang = bool(a.get("lang"))
        if tag == "title":
            self.title = True
        if a.get("id"):
            self.ids.append((a["id"], line))
        for k in ("href", "src", "poster"):
            if a.get(k) is not None:
                self.refs.append((tag, a[k], line))
        if tag == "meta":
            if (a.get("http-equiv") or "").lower() == "content-security-policy":
                self.csp = a.get("content") or " "
            if a.get("property") in ("og:image", "og:url") or a.get("name") == "twitter:image":
                self.refs.append((tag, a.get("content") or "", line))
        if tag == "script" and a.get("type") == "application/ld+json":
            self._ld = ([], line)

    def handle_data(self, d):
        if self._ld is not None:
            self._ld[0].append(d)

    def handle_endtag(self, tag):
        if tag == "script" and self._ld is not None:
            self.ld.append(("".join(self._ld[0]), self._ld[1]))
            self._ld = None


def page_url(rel):
    p = rel.as_posix()
    if p == "index.html":
        return "/"
    if p.endswith("/index.html"):
        return "/" + p[: -len("index.html")]
    return "/" + p


def target(path):
    """Maps a URL path to the file GitHub Pages would serve, or None."""
    path = unquote(path)
    f = root / path.lstrip("/")
    if path.endswith("/"):
        f = f / "index.html"
    elif f.is_dir():
        f = f / "index.html"
    elif not f.exists() and (root / (path.lstrip("/") + ".html")).exists():
        f = root / (path.lstrip("/") + ".html")
    return f if f.is_file() else None


pages = {}
for f in sorted(root.rglob("*.html")):
    rel = f.relative_to(root)
    if skipped(rel):
        continue
    p = Page()
    p.feed(f.read_text(encoding="utf-8"))
    pages[f.resolve()] = (rel, p)

for f, (rel, p) in pages.items():
    if not p.lang:
        report(rel, "<html> etiketinde lang yok / missing lang on <html>")
    if not p.title:
        report(rel, "<title> yok / missing <title>")
    if not p.csp:
        report(rel, "CSP meta etiketi yok / missing CSP meta tag")
    elif "require-trusted-types-for 'script'" not in p.csp:
        report(rel, "CSP Trusted Types'ı zorunlu kılmıyor / CSP does not require Trusted Types")
    seen = {}
    for i, line in p.ids:
        if i in seen:
            report(rel, f'"{i}" kimliği iki kez kullanılmış / duplicate id "{i}" (ilk / first: {seen[i]})', line)
        seen.setdefault(i, line)
    for text, line in p.ld:
        try:
            json.loads(text)
        except ValueError as e:
            report(rel, f"JSON-LD okunamadı / invalid JSON-LD: {e}", line)
    here = BASE + page_url(rel)
    for tag, url, line in p.refs:
        url = url.strip()
        if not url or url.startswith(("mailto:", "tel:", "data:", "javascript:")):
            continue
        full = urljoin(here, url)
        u = urlsplit(full)
        if f"{u.scheme}://{u.netloc}" != BASE or u.path.startswith(PROJECTS):
            continue
        dst = target(u.path)
        if dst is None:
            report(rel, f"bulunamayan dosya / missing target: {url}", line)
            continue
        if u.fragment and dst.suffix == ".html":
            ids = {i for i, _ in pages[dst.resolve()][1].ids} if dst.resolve() in pages else set()
            if u.fragment not in ids:
                report(rel, f"sayfada böyle bir kimlik yok / no such anchor: {url}", line)


def xml_locs(name, tag):
    f = root / name
    try:
        tree = ET.parse(f)
    except (ET.ParseError, OSError) as e:
        report(name, f"XML okunamadı / unreadable XML: {e}")
        return
    for el in tree.iter():
        if el.tag.split("}")[-1] == tag and el.text:
            url = el.text.strip()
            if url.startswith(BASE) and target(urlsplit(url).path) is None:
                report(name, f"bulunamayan adres / missing page: {url}")


xml_locs("sitemap.xml", "loc")
xml_locs("feed.xml", "link")

try:
    man = json.loads((root / "manifest.webmanifest").read_text(encoding="utf-8"))
    for icon in man.get("icons", []):
        if target(icon["src"]) is None:
            report("manifest.webmanifest", f"ikon bulunamadı / missing icon: {icon['src']}")
except (ValueError, OSError) as e:
    report("manifest.webmanifest", f"okunamadı / unreadable: {e}")

sw = (root / "sw.js").read_text(encoding="utf-8")
core = re.search(r"const CORE = \[(.*?)\];", sw, re.S)
for path in re.findall(r'"(/[^"]*)"', core.group(1) if core else ""):
    if target(path) is None:
        report("sw.js", f"önbellek listesindeki dosya yok / cached file missing: {path}")

sec = (root / ".well-known" / "security.txt").read_text(encoding="utf-8")
m = re.search(r"^Expires:\s*(\d{4}-\d{2}-\d{2})", sec, re.M)
if not m:
    report(".well-known/security.txt", "Expires satırı yok / missing Expires")
else:
    left = (datetime.date.fromisoformat(m.group(1)) - datetime.date.today()).days
    if left < 0:
        report(".well-known/security.txt", f"süresi dolmuş / expired on {m.group(1)}")
    elif left < ERR_DAYS:
        report(".well-known/security.txt", f"{left} gün içinde doluyor, yenile / expires in {left} days")
    elif left < 60:
        report(".well-known/security.txt", f"{left} gün içinde doluyor, yenile / expires in {left} days", level="warning")

print(f"{len(pages)} sayfa denetlendi / pages checked, {problems} sorun / problems")
sys.exit(1 if problems else 0)
