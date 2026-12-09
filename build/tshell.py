"""Shared shell for the Tariff Desk static site.

Every page is generated from these helpers so the head, the navigation,
the footer and the structured data cannot drift apart between pages.
"""
import html
import re

BASE = "https://shining-startree.github.io/us-tariff-landed-cost-calculator"
NAME = "Tariff Desk"
DATA_DATE = "2026-12-10"
CSS_VERSION = "6"
JS_VERSION = "5"

NAV = [
    ("", "Calculator"),
    ("air-vs-ocean/", "Air vs ocean"),
    ("mpf-hmf/", "MPF &amp; HMF"),
    ("guides/", "Guides"),
    ("about.html", "About"),
]


def esc(s):
    return html.escape(s, quote=True)


def url(path=""):
    """Absolute URL — canonical, og:url, sitemap, structured data."""
    return f"{BASE}/{path}"


def link(path=""):
    """Root-relative link — works at any directory depth on GitHub Pages."""
    return f"/us-tariff-landed-cost-calculator/{path}"


def header(current=""):
    links = []
    for href, label in NAV:
        cls = ' class="is-current" aria-current="page"' if href == current else ""
        links.append(f'        <a href="{link(href)}"{cls}>{label}</a>')
    return f"""<header class="site-header" id="top">
  <div class="wrap header-inner">
    <a class="brand" href="{link()}">
      <svg class="brand-mark" viewBox="0 0 44 44" aria-hidden="true" focusable="false">
        <rect x="1" y="1" width="42" height="42" rx="9" fill="#221C16"/>
        <path d="M11 15h22v13H11z" fill="none" stroke="#F6F1E6" stroke-width="1.6"/>
        <path d="M11 21h13M11 25h9" stroke="#B23327" stroke-width="2.4" stroke-linecap="round"/>
        <path d="M15 28v5h14v-5" fill="none" stroke="#F6F1E6" stroke-width="1.6"/>
        <path d="M32 9v5M29.5 11.5h5" stroke="#B23327" stroke-width="1.8" stroke-linecap="round"/>
      </svg>
      <span class="brand-text">
        <strong>Tariff Desk</strong>
        <small>US duty &amp; landed cost</small>
      </span>
    </a>
    <div class="header-actions">
      <nav class="header-nav" aria-label="Main">
{chr(10).join(links)}
      </nav>
      <span class="pill">Free · no signup</span>
    </div>
  </div>
  <nav class="mobile-nav" aria-label="Main (compact)">
    <div class="wrap">
{chr(10).join('      <a href="%s">%s</a>' % (link(h), l) for h, l in NAV)}
    </div>
  </nav>
</header>"""


def footer():
    return f"""<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div class="footer-about">
        <a class="brand" href="{link()}" style="margin-bottom:12px">
          <svg class="brand-mark" viewBox="0 0 44 44" aria-hidden="true" focusable="false">
            <rect x="1" y="1" width="42" height="42" rx="9" fill="#221C16"/>
            <path d="M11 15h22v13H11z" fill="none" stroke="#F6F1E6" stroke-width="1.6"/>
            <path d="M11 21h13M11 25h9" stroke="#B23327" stroke-width="2.4" stroke-linecap="round"/>
            <path d="M15 28v5h14v-5" fill="none" stroke="#F6F1E6" stroke-width="1.6"/>
          </svg>
          <span class="brand-text"><strong>Tariff Desk</strong><small>US duty &amp; landed cost</small></span>
        </a>
        <p>Landed cost, duty stack and margin for importers who buy by the unit. Free, no account, nothing about your shipment leaves the browser.</p>
      </div>
      <div>
        <h4>Tools</h4>
        <ul>
          <li><a href="{link()}">Landed cost calculator</a></li>
          <li><a href="{link('air-vs-ocean/')}">Air vs ocean break-even</a></li>
          <li><a href="{link('mpf-hmf/')}">MPF &amp; HMF calculator</a></li>
        </ul>
      </div>
      <div>
        <h4>Guides</h4>
        <ul>
          <li><a href="{link('guides/2026-duty-stack.html')}">The 2026 duty stack</a></li>
          <li><a href="{link('guides/de-minimis-2026.html')}">De minimis is gone</a></li>
          <li><a href="{link('guides/mpf-hmf-explained.html')}">MPF &amp; HMF explained</a></li>
          <li><a href="{link('guides/section-301-lists.html')}">Which 301 list?</a></li>
        </ul>
      </div>
      <div>
        <h4>Site</h4>
        <ul>
          <li><a href="{link('about.html')}">About &amp; sources</a></li>
          <li><a href="{link('contact.html')}">Contact</a></li>
          <li><a href="{link('privacy.html')}">Privacy</a></li>
        </ul>
      </div>
    </div>
    <div class="footer-bottom">
      <p>Rates checked {DATA_DATE} against HTSUS 2026 Revision 23, USTR notices and CBP user-fee notices. Estimates only — not legal, classification or brokerage advice. Tariff Desk is not affiliated with CBP, USTR or USITC.</p>
      <p>© <span id="yr">2026</span> Tariff Desk</p>
    </div>
  </div>
</footer>
<script src="{link('site.js')}?v={JS_VERSION}" defer></script>"""


def head(title, description, path="", jsonld="", og_title=None, og_desc=None, extra_head=""):
    canonical = url(path)
    og_title = og_title or title
    og_desc = og_desc or description
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{canonical}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#F6F1E6">
<meta name="author" content="{NAME}">

<meta property="og:type" content="website">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{esc(og_title)}">
<meta property="og:description" content="{esc(og_desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{url('og-image.png')}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Tariff Desk — US import tariff and landed cost calculator">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(og_title)}">
<meta name="twitter:description" content="{esc(og_desc)}">
<meta name="twitter:image" content="{url('og-image.png')}">

<link rel="icon" href="{link('favicon.svg')}" type="image/svg+xml">
<link rel="icon" href="{link('favicon-32.png')}" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{link('apple-touch-icon.png')}" sizes="180x180">
<link rel="stylesheet" href="{link('styles.css')}?v={CSS_VERSION}">
<link rel="stylesheet" href="{link('tariff.css')}?v={CSS_VERSION}">
{jsonld}
{extra_head}</head>"""


def page(title, description, body, path="", current="", jsonld="", og_title=None, og_desc=None, extra_head="", extra_scripts=""):
    # Wide tables scroll inside their own box instead of pushing the page sideways.
    body = re.sub(r"(?<!<div class=\"table-scroll\">)<table>(.*?)</table>",
                  r'<div class="table-scroll"><table>\1</table></div>', body, flags=re.S)
    return (
        head(title, description, path, jsonld, og_title, og_desc, extra_head)
        + "\n"
        + f"""<body>
<a class="skip" href="#main">Skip to content</a>
{header(current)}
<main id="main">
{body}
</main>
{footer()}
{extra_scripts}
</body>
</html>
"""
    )
