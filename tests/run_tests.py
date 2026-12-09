"""Run tests/calc.test.js in QuickJS (no Node or Chromium runtime is available here)."""
import pathlib, sys, quickjs

ROOT = pathlib.Path(__file__).resolve().parent.parent
ctx = quickjs.Context()

ctx.eval("var window = {}; var self = window; var logs = [];")
ctx.eval("var console = { log: function(){ logs.push(Array.prototype.slice.call(arguments).join(' ')); } };")
ctx.eval((ROOT / "core.js").read_text())
ctx.eval((ROOT / "tests" / "calc.test.js").read_text())

res = ctx.eval("JSON.stringify(window.__TD_TEST || null)")
logs = ctx.eval("logs.join('\\n')")
print(logs)
print(res)
if not res or '"fail":0' not in res:
    print("TESTS FAILED")
    sys.exit(1)
