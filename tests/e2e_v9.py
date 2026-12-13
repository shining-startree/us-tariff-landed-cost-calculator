#!/usr/bin/env python3
"""Tariff Desk — HTSUS search and whole-shipment quote, end to end.

Serves this folder over HTTP (the page fetches data/hts-index.json, which a
file:// page cannot read), then drives the real pages in headless Chromium:

  * the search finds 8518.22 for "bluetooth speaker" and 6109.10 for "cotton t-shirt"
  * a hit fills the MFN rate, the HTS code and the print sheet
  * chapter 99 lines are hidden unless asked for
  * the shipment page charges MPF and HMF once for the whole entry
  * the CSV has one row per line plus the shipment totals
  * the LTL class comes out of the density

    LD_LIBRARY_PATH=/workspace/tmp/libs/usr/lib/x86_64-linux-gnu python3 tests/e2e_v9.py
"""
import csv
import functools
import http.server
import io
import json
import socketserver
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "out"
OUT.mkdir(parents=True, exist_ok=True)
EXE = "/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
PORT = 8791

checks = []


def check(name, ok, detail=""):
    checks.append({"name": name, "pass": bool(ok), "detail": str(detail)})
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else "  → " + str(detail)))


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def serve():
    """Bind port 0 so a crashed run never blocks the next one."""
    handler = functools.partial(Quiet, directory=str(ROOT))
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    httpd.daemon_threads = True
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd


def click(page, sel):
    """The header is sticky, so a plain click can be intercepted; click the node."""
    page.eval_on_selector(sel, "e => e.click()")


def main():
    httpd = serve()
    base = f"http://127.0.0.1:{httpd.server_address[1]}"
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=EXE, args=["--no-sandbox"])
        context = browser.new_context(viewport={"width": 1400, "height": 1000}, accept_downloads=True)
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)

        # ---------- calculator page: HTS search ----------
        page.goto(base + "/index.html", wait_until="load")
        page.wait_for_function("document.documentElement.dataset.ready !== undefined || window.TD !== undefined")
        page.fill("#hts-q", "bluetooth speaker")
        click(page, "#hts-form button[type=submit]")
        page.wait_for_selector("#hts-results .hts-result", timeout=60000)
        results = page.eval_on_selector_all("#hts-results .hts-code", "els => els.map(e => e.textContent)")
        check("the loudspeaker headings come first", results and results[0].startswith("8518.2"), results[:5])
        check("8518.22 is in the first three hits", any(r.startswith("8518.22") for r in results[:3]), results[:5])
        hit_rate = page.eval_on_selector("#hts-results .hts-result .hts-rate", "e => e.textContent")
        check("the result carries the USITC general rate", hit_rate.strip() in ("Free", "0%"), hit_rate)

        click(page, "#hts-results .hts-result .hts-use")
        page.wait_for_timeout(300)
        check("using the line fills the MFN field", page.input_value("#mfn") in ("0", "0.0"), page.input_value("#mfn"))
        check("the HTS code is shown above the calculator", "8518.2" in page.inner_text("#preset-meta"), page.inner_text("#preset-meta"))
        check("the nearest heading is explained", "loudspeaker" in page.inner_text("#preset-hts").lower(), page.inner_text("#preset-hts")[:120])
        sheet = page.inner_html("#print-sheet")
        check("the print sheet names the HTS line", "8518.2" in sheet, sheet[:160])

        page.fill("#hts-q", "6109.10")
        click(page, "#hts-form button[type=submit]")
        page.wait_for_function("() => document.querySelectorAll('#hts-results .hts-code').length > 0")
        results = page.eval_on_selector_all("#hts-results .hts-code", "els => els.map(e => e.textContent)")
        check("a code prefix finds the t-shirt line", any(r.startswith("6109.10") for r in results), results[:3])

        page.fill("#hts-q", "cotton t-shirt")
        click(page, "#hts-form button[type=submit]")
        page.wait_for_function("() => document.querySelectorAll('#hts-results .hts-code').length > 0")
        results = page.eval_on_selector_all("#hts-results .hts-code", "els => els.map(e => e.textContent)")
        check("a plain product phrase finds the same line", any(r.startswith("6109.10") for r in results), results[:3])

        page.fill("#hts-q", "9903.88.03")
        click(page, "#hts-form button[type=submit]")
        page.wait_for_timeout(1200)
        flat = page.eval_on_selector_all("#hts-results .hts-code", "els => els.map(e => e.textContent)")
        check("chapter 99 is hidden by default", not any(r.startswith("9903") for r in flat), flat[:3])
        page.eval_on_selector("#hts-ch99", "e => { e.checked = true; e.dispatchEvent(new Event('change', {bubbles:true})); }")
        page.fill("#hts-q", "9903.88.03")
        click(page, "#hts-form button[type=submit]")
        page.wait_for_function("() => document.querySelectorAll('#hts-results .hts-code').length > 0")
        with99 = page.eval_on_selector_all("#hts-results .hts-code", "els => els.map(e => e.textContent)")
        check("the chapter 99 toggle brings them back", any(r.startswith("9903.88.03") for r in with99), with99[:3])
        stamp = page.inner_text("#hts-stamp")
        check("the index names its revision", "HTS" in stamp, stamp)
        page.screenshot(path=str(OUT / "v9-hts-search.png"), full_page=False)

        # ---------- shipment page ----------
        page.goto(base + "/shipment/index.html", wait_until="load")
        page.wait_for_function("document.documentElement.dataset.shipmentReady === '1'", timeout=20000)
        click(page, "#example-lines")
        page.wait_for_timeout(400)
        totals = page.inner_text("#totals")
        check("the example order totals a landed cost", "landed cost" in totals.lower() and "$" in totals, totals[:120])
        rows = page.eval_on_selector_all("#quote-body tr", "els => els.length")
        check("three lines are quoted", rows == 3, rows)

        state = page.evaluate("() => { const t = window.TD_SHIPMENT.compute(); return {value:t.totalValue, duty:t.totalDuty, mpf:t.mpf.amount, hmf:t.hmf, entry:t.entry, landed:t.landed, lines:t.lines.length}; }")
        check("MPF is charged once on the whole value", abs(state["mpf"] - min(max(state["value"] * 0.003464, 34.58), 670.86)) < 0.02, state)
        check("HMF is 0.125% of the ocean cargo", abs(state["hmf"] - state["value"] * 0.00125) < 0.02, state)
        check("entry type follows the total value", state["entry"] == "formal", state["entry"])

        # a shipment whose fees were charged per line would overstate the cost
        per_line = page.evaluate("""() => {
            let fees = 0, duty = 0, value = 0;
            window.TD_SHIPMENT.state.lines.forEach((l) => {
                const r = window.TD.compute({qty:+l.qty, unitCost:+l.unitCost, origin:l.origin, mode:'ocean',
                    entry:'formal', mfn:+l.mfn, s301:l.s301, s232:l.s232, freight:0, insurance:0, broker:0, other:0});
                fees += r.mpf.amount; duty += r.dutyTotal; value += r.value;
            });
            return {perLineFees: fees, onceFees: window.TD_SHIPMENT.compute().mpf.amount};
        }""")
        check("charging MPF per line would overstate the fees", per_line["perLineFees"] > per_line["onceFees"] * 1.5, per_line)

        # CSV
        with page.expect_download() as info:
            click(page, "#csv-btn")
        csv_path = OUT / "quote.csv"
        info.value.save_as(str(csv_path))
        text = csv_path.read_text("utf-8")
        parsed = list(csv.reader(io.StringIO(text)))
        header = parsed[0]
        check("the CSV has a machine-readable header", "hts" in header and "landed_per_unit_usd" in header, header)
        data_rows = [r for r in parsed[1:] if r and r[0] in ("1", "2", "3")]
        check("the CSV has one row per line", len(data_rows) == 3, len(data_rows))
        check("the CSV carries the shipment total", any("landed total" in (r[1] if len(r) > 1 else "") for r in parsed), parsed[-3:])

        # LTL mode → density class
        click(page, "[data-seg='mode'] button[data-mode='ltl']")
        page.wait_for_timeout(400)
        ltl = page.inner_html("#ltl-out")
        check("LTL mode reports a density class", "class" in ltl.lower() and "pcf" in ltl and "13-subprovision" in ltl, ltl[:200])
        check("the LTL accessorial field appears", page.is_visible("#ltl-accessorials"))

        page.click("#print-btn") if False else None
        page.screenshot(path=str(OUT / "v9-shipment.png"), full_page=False)

        # a link from the LTL tool fills line 1 and switches to LTL truck
        page.goto(base + "/shipment/#f=12&u=100&c=20&class=85", wait_until="load")
        page.wait_for_function("document.documentElement.dataset.shipmentReady === '1'")
        filled = page.evaluate("() => ({qty: window.TD_SHIPMENT.state.lines[0].qty, cost: window.TD_SHIPMENT.state.lines[0].unitCost, freight: document.getElementById('ship-freight').value, mode: window.TD_SHIPMENT.state.mode})")
        check("an LTL link fills line 1 and the freight", filled["qty"] == 100 and filled["cost"] == 20 and filled["freight"] == "1200", filled)
        check("an LTL link switches the mode to truck", filled["mode"] == "ltl", filled["mode"])

        check("no JavaScript errors on either page", not errors, errors[:3])
        browser.close()
    httpd.shutdown()

    failed = [c for c in checks if not c["pass"]]
    (OUT / "v9-results.json").write_text(json.dumps({"checks": checks}, indent=2), "utf-8")
    print("\n%d checks, %d failed" % (len(checks), len(failed)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
