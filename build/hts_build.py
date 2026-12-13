#!/usr/bin/env python3
"""Build the static HTSUS search index for Tariff Desk.

Source: the USITC's own HTS export (the same table hts.usitc.gov renders),
fetched as JSON for headings 0101 through 9999. The REST endpoint refuses a
browser Origin header, which is why this runs in GitHub Actions (weekly) and
the site loads the built JSON instead of calling USITC from the page.

Output: data/hts-index.json

  {
    "dataDate": "2026-12-13",          # when this build ran
    "source": "<export url>",
    "revision": "2026 HTS Revision 24", # if USITC names one in the payload
    "count": 10877,
    "columns": ["htsno","desc","general","special","other","units","chapter","parent"],
    "rows": [[...], ...]
  }

Each row is one 8- or 10-digit statistical line (the lines a broker files
under), with the description that applies to it and the three duty columns
copied verbatim. 4-digit headings and 2-digit chapters are kept as
`parent`/`chapter` context only, so the file stays small.

Usage:
    python3 build/hts_build.py            # download and write the index
    python3 build/hts_build.py --check    # fail if the built file is missing/stale
"""
import argparse
import datetime as dt
import gzip
import json
import re
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "data" / "hts-index.json"
EXPORT = "https://hts.usitc.gov/reststop/exportList?from=0101&to=9999&format=JSON&styles=false"
def fetch(url=EXPORT, timeout=180):
    """USITC answers 403 to browser-style and bot-style User-Agents alike and
    200 only to curl's default one (tested 2026-12-13), so curl is the fetch."""
    import subprocess

    got = subprocess.run(
        ["curl", "-sS", "--fail", "--max-time", str(timeout), "-A", "curl/8.5.0", url],
        capture_output=True,
    )
    if got.returncode == 0 and got.stdout[:1] == b"[":
        return json.loads(got.stdout.decode("utf-8"))
    # fallback: plain urllib, in case USITC relaxes the agent check later
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
    return json.loads(raw.decode("utf-8"))


def clean(text):
    if text is None:
        return ""
    s = str(text)
    s = s.replace("\r", " ").replace("\n", " ")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def digits_only(htsno):
    return re.sub(r"\D", "", htsno or "")


def build(rows):
    """Turn the indent-ordered export into flat 8/10-digit lines plus a
    description dictionary for their 4-, 6- and 8-digit parents.

    The export is inconsistent about levels: some subheadings arrive already
    merged with their statistical line (8518.22.00.00 is a single row), and a
    10-digit line's own description is often just "Males" or "Other". So the
    hierarchy is read from the code itself, and every 4/6/8-digit description
    is kept once in `heads`; the page composes the searchable path from them.
    """
    heads = {}  # 4-, 6- or 8-digit code -> its own description
    out = []
    revision = ""
    for rec in rows:
        htsno = clean(rec.get("htsno"))
        if not htsno:
            continue
        desc = clean(rec.get("description"))
        d = digits_only(htsno)
        # the export names its own revision in the first rows' footnotes on some runs
        for fn in rec.get("footnotes") or []:
            v = clean(fn.get("value"))
            m = re.search(r"Revision\s+\d+", v)
            if m and not revision:
                revision = "2026 HTS " + m.group(0)

        if d and len(d) in (4, 6, 8) and desc and htsno not in heads:
            heads[htsno] = desc

        if len(d) not in (8, 10):
            continue

        h4 = d[:4]
        h6 = d[:6]
        p8 = d[:8]
        out.append([
            htsno,
            desc,
            clean(rec.get("general")),
            clean(rec.get("special")),
            clean(rec.get("other")),
            " ".join(clean(u) for u in (rec.get("units") or []) if clean(u)),
            h4 if h4 in heads else "",
            h6 if h6 in heads else "",
            p8 if p8 in heads else "",
        ])
    out.sort(key=lambda r: digits_only(r[0]))
    return out, heads, revision


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="only verify the built file is present and fresh")
    ap.add_argument("--max-age-days", type=int, default=14, help="staleness limit for --check")
    ap.add_argument("--input", help="read a local export JSON instead of downloading")
    args = ap.parse_args()

    if args.check:
        if not OUT.exists():
            print("hts-index.json is missing — run build/hts_build.py")
            return 1
        doc = json.loads(OUT.read_text("utf-8"))
        built = dt.date.fromisoformat(doc["dataDate"])
        age = (dt.date.today() - built).days
        print(f"{doc['count']} lines, built {doc['dataDate']} ({age} days old)")
        if age > args.max_age_days:
            print(f"stale: older than {args.max_age_days} days")
            return 1
        return 0

    if args.input:
        rows = json.loads(Path(args.input).read_text("utf-8"))
    else:
        print("downloading USITC export…", file=sys.stderr)
        rows = fetch()
    print(f"{len(rows)} export rows", file=sys.stderr)
    built, heads, revision = build(rows)
    doc = {
        "dataDate": dt.date.today().isoformat(),
        "source": EXPORT,
        "revision": revision or "2026 HTS",
        "count": len(built),
        "columns": ["htsno", "desc", "general", "special", "other", "units", "h4", "h6", "p8"],
        "heads": heads,
        "rows": built,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(doc, ensure_ascii=False, separators=(",", ":"))
    OUT.write_text(payload, "utf-8")
    gz = len(gzip.compress(payload.encode("utf-8"), 9))
    print(f"wrote {OUT} — {len(built)} lines, {len(payload)/1e6:.2f} MB raw, {gz/1e6:.2f} MB gzip")
    return 0


if __name__ == "__main__":
    sys.exit(main())
