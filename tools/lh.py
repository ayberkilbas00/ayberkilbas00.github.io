"""Lighthouse raporlarını özetler, puanları bir önceki yayınla karşılaştırır ve lighthouse.json yazar.

Summarizes Lighthouse JSON reports, compares the scores with the previous deploy and writes lighthouse.json,
which the home page's X-ray mode shows.
- Bir puan önceki yayına göre düşerse uyarı verir / warns when a score drops below the previous deploy's.
- Erişilebilirlik, en iyi uygulamalar ya da SEO 90'ın altına inerse 1 ile çıkar ve yayın durur.
  Exits 1 (and the deploy stops) when accessibility, best practices or SEO falls below 90.
Kullanım / usage:  python tools/lh.py RAPOR_KLASÖRÜ / REPORT_DIR  ÇIKTI / OUTPUT.json  [--prev URL]
Rapor adları / report names:  <desktop|mobile>--<sayfa / page>.report.json
"""
import datetime
import json
import os
import pathlib
import sys
import urllib.request

args = sys.argv[1:]
prev_url = None
if "--prev" in args:
    i = args.index("--prev")
    prev_url = args[i + 1]
    del args[i:i + 2]
src, dst = pathlib.Path(args[0]), pathlib.Path(args[1])

PAGES = {"home": "/", "simdi": "/simdi/", "yazi": "/yazilar/bu-site-nasil-korunuyor/", "tesekkurler": "/tesekkurler/"}
CATS = ("performance", "accessibility", "best-practices", "seo")
NAMES = {"performance": "Performans / Performance", "accessibility": "Erişilebilirlik / Accessibility",
         "best-practices": "En iyi uygulamalar / Best practices", "seo": "SEO"}
# Bunların altı hata / below these is an error. Performans CI makinesine göre oynadığı için yalnızca uyarı.
# Performance depends on the CI machine, so it only ever warns.
MIN = {"accessibility": 0.9, "best-practices": 0.9, "seo": 0.9}
# Önceki yayına göre bu kadar düşüş uyarı / a drop this large compared with the previous deploy warns
DROP = {"performance": 0.08, "accessibility": 0.02, "best-practices": 0.02, "seo": 0.02}
CI = os.environ.get("GITHUB_ACTIONS") == "true"


def say(level, msg):
    print(f"::{level}::{msg}" if CI else f"{level.upper()}: {msg}")


prev = {}
if prev_url:
    try:
        req = urllib.request.Request(prev_url, headers={"User-Agent": "lighthouse-summary", "Cache-Control": "no-cache"})
        with urllib.request.urlopen(req, timeout=20) as r:
            p = json.load(r)
        prev = {"desktop": p.get("pages") or {}, "mobile": p.get("mobile") or {}}
        print(f"önceki ölçüm / previous run: {p.get('date', '?')} {p.get('commit', '')}")
    except Exception as e:  # ilk yayında dosya yok / there is no file before the first deploy
        print(f"önceki ölçüm yok / no previous run ({e})")

out = {"date": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
       "commit": os.environ.get("GITHUB_SHA", "")[:7], "preset": "desktop", "pages": {}, "mobile": {}}
rows, errors, lost = [], 0, []

reports = sorted(src.glob("*.report.json"))
if not reports:
    say("error", f"rapor yok / no reports in {src}")
    sys.exit(1)
for f in reports:
    preset, page = f.name.split(".")[0].split("--", 1)
    data = json.loads(f.read_text(encoding="utf-8"))
    cats = data.get("categories", {})
    score = {c: cats[c]["score"] for c in CATS if c in cats}
    path = PAGES.get(page, page)
    (out["pages"] if preset == "desktop" else out["mobile"])[path] = score
    before = prev.get(preset, {}).get(path, {})
    rows.append((preset, path, score, before))
    for c in CATS:
        v, b = score.get(c), before.get(c)
        if v is None:
            errors += 1
            say("error", f"{preset} {path}: {c} ölçülemedi / could not be measured")
            continue
        if c in MIN and v < MIN[c]:
            errors += 1
            say("error", f"{preset} {path}: {c} {round(v * 100)} < {round(MIN[c] * 100)}")
        if isinstance(b, (int, float)) and b - v >= DROP[c] - 1e-9:
            say("warning", f"{preset} {path}: {c} {round(b * 100)} → {round(v * 100)}, önceki yayından düşük / lower than the previous deploy")
    # Puan kaybettiren denetimler (performansta yalnızca 90'ın altındaki ölçütler)
    # Audits that cost points (for performance only the metrics below 90)
    for c in CATS:
        for ref in cats.get(c, {}).get("auditRefs", []):
            a = data.get("audits", {}).get(ref.get("id"), {})
            sc = a.get("score")
            if not ref.get("weight") or sc is None or sc >= (0.9 if c == "performance" else 1):
                continue
            why = " ".join(str(a.get("explanation") or a.get("displayValue") or "").split())[:160]
            lost.append(f"{preset} `{path}` · {NAMES[c]}: {a.get('title', ref.get('id'))} ({round(sc * 100)})" + (f" — {why}" if why else ""))

dst.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def cell(v, b):
    if v is None:
        return "–"
    s = str(round(v * 100))
    if isinstance(b, (int, float)) and round(v * 100) != round(b * 100):
        d = round(v * 100) - round(b * 100)
        s += f" ({'+' if d > 0 else '−'}{abs(d)})"
    return s


table = ["| Ayar / Preset | Sayfa / Page | " + " | ".join(NAMES[c] for c in CATS) + " |",
         "|---|---|" + "---|" * len(CATS)]
table += [f"| {p} | `{path}` | " + " | ".join(cell(s.get(c), b.get(c)) for c in CATS) + " |" for p, path, s, b in rows]
print("\n".join(table))
if lost:
    print("\nPuan kaybettiren denetimler / audits that cost points:\n" + "\n".join("- " + x for x in lost))
summary = os.environ.get("GITHUB_STEP_SUMMARY")
if summary:
    with open(summary, "a", encoding="utf-8") as fh:
        fh.write("### Lighthouse\n\nParantez içi: önceki yayına göre fark / in brackets: change since the previous deploy\n\n"
                 + "\n".join(table) + "\n")
        if lost:
            fh.write("\n<details><summary>Puan kaybettiren denetimler / audits that cost points</summary>\n\n"
                     + "\n".join("- " + x for x in lost) + "\n\n</details>\n")
sys.exit(1 if errors else 0)
