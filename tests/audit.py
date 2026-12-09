"""Static audit: markup balance, local links, head metadata, size budget."""
import pathlib, re, sys
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}
PREFIX = "/us-tariff-landed-cost-calculator/"

fails = []
def fail(msg): fails.append(msg); print("FAIL", msg)

class Checker(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.path = path
        self.links = []
        self.h1 = 0
        self.in_h1 = False
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag not in VOID:
            self.stack.append((tag, self.getpos()))
        if tag == 'h1':
            self.h1 += 1
        for k in ('href', 'src'):
            if k in a and a[k]:
                self.links.append((a[k], tag))
    def handle_startendtag(self, tag, attrs):
        a = dict(attrs)
        for k in ('href', 'src'):
            if k in a and a[k]:
                self.links.append((a[k], tag))
    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack:
            fail(f"{self.path}: stray </{tag}> at {self.getpos()}")
            return
        top, pos = self.stack.pop()
        if top != tag:
            fail(f"{self.path}: <{top}> opened at {pos} closed by </{tag}> at {self.getpos()}")

pages = sorted(p for p in ROOT.rglob("*.html") if 'build' not in p.parts)
for page in pages:
    html = page.read_text()
    rel = page.relative_to(ROOT)
    c = Checker(rel)
    c.feed(html)
    c.close()
    for tag, pos in c.stack:
        fail(f"{rel}: unclosed <{tag}> at {pos}")
    if c.h1 != 1:
        fail(f"{rel}: {c.h1} h1 elements")
    for need in ('<title>', 'name="description"', 'rel="canonical"', 'og:image'):
        if need not in html:
            fail(f"{rel}: missing {need}")
    # local links resolve
    for href, tag in c.links:
        if href.startswith('http') or href.startswith('mailto:') or href.startswith('#'):
            continue
        if href.startswith(PREFIX):
            target = href[len(PREFIX):]
        elif href.startswith('/'):
            fail(f"{rel}: root link outside site {href}")
            continue
        else:
            target = str(pathlib.PurePosixPath(str(rel.parent)) / href)
        target = target.split('#')[0].split('?')[0]
        if target in ('', '.'):
            target = 'index.html'
        p = ROOT / target
        if target.endswith('/'):
            p = ROOT / (target + 'index.html')
        if not p.exists():
            fail(f"{rel}: broken link {href} -> {target}")

# byte budget for the calculator page's own assets
js = sum((ROOT / f).stat().st_size for f in ('core.js', 'app.js', 'site.js'))
css = sum((ROOT / f).stat().st_size for f in ('styles.css', 'tariff.css'))
print(f"\nJS {js/1024:.1f} KB · CSS {css/1024:.1f} KB · pages {len(pages)}")
if js > 90_000: fail(f"JS budget exceeded: {js}")
if css > 90_000: fail(f"CSS budget exceeded: {css}")

print("\nclean" if not fails else f"\n{len(fails)} problems")
sys.exit(1 if fails else 0)
