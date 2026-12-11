#!/usr/bin/env python3
"""
mouseclicktest.net static site generator.

Pure static HTML/CSS/JS output. No framework, no build step at runtime.
This script is the single source of truth for shared layout, page data and
the FIRST_PUBLISHED map that locks sitemap lastmod values.

Usage:  python build.py
"""
import os, json, html, re, hashlib

ROOT = os.path.dirname(os.path.abspath(__file__))
DOMAIN = "https://mouseclicktest.net"
EMAIL = "contact@mouseclicktest.net"
TODAY = "2026-11-27"

# ---------------------------------------------------------------------------
# LOCKED first-publish dates. lastmod reads ONLY from this table, never from
# file mtime. When a new page goes live, add one line here and never edit it.
# ---------------------------------------------------------------------------
# Every page on this site went live together on 2026-11-27. lastmod must show
# the real publish day, not the planned schedule date from the topic sheet.
LIVE_DATE = "2026-11-27"

FIRST_PUBLISHED = {
    "/":             LIVE_DATE,
    "/blog/":        LIVE_DATE,
    "/tool/":        LIVE_DATE,
    "/about-us/":    LIVE_DATE,
    "/privacy/":     LIVE_DATE,
    "/terms/":       LIVE_DATE,
    "/contact-us/":  LIVE_DATE,
    "/faq/":         LIVE_DATE,
    "/blog/best-wireless-gaming-mouse/":     LIVE_DATE,
    "/blog/why-is-my-mouse-lagging/":        LIVE_DATE,
    "/blog/what-is-polling-rate-on-a-mouse/":LIVE_DATE,
    "/blog/how-to-fix-mouse-double-clicking/":LIVE_DATE,
    "/tool/mouse-latency-test/":       LIVE_DATE,
    "/tool/mouse-polling-rate-checker/":LIVE_DATE,
    "/tool/mouse-dpi-checker/":        LIVE_DATE,
    "/tool/psa-method-calculator/":    LIVE_DATE,
    "/tool/double-click-test/":        LIVE_DATE,
    "/tool/edpi-calculator/":          LIVE_DATE,
    "/tool/mouse-wheel-tester/":       LIVE_DATE,
    "/tool/clicks-per-minute-test/":   LIVE_DATE,
    "/tool/right-click-cps-test/":     LIVE_DATE,
    "/tool/mouse-accuracy-test/":      LIVE_DATE,
}

PRIORITY = {
    "/": 1.0,
    "/blog/": 0.8,
    "/tool/": 0.8,
    "/about-us/": 0.4,
    "/privacy/": 0.4,
    "/terms/": 0.4,
    "/contact-us/": 0.4,
    "/faq/": 0.4,
}

# ---------------------------------------------------------------------------
# Page data
# ---------------------------------------------------------------------------
BLOG_POSTS = [
    {
        "slug": "best-wireless-gaming-mouse",
        "title": "Best Wireless Gaming Mouse in 2026",
        "cat": "Buying Guide",
        "date": "2026-11-27",
        "excerpt": "Latency, sensor quality and weight compared across the top picks, so you can choose a wireless mouse that keeps up with competitive play.",
        "glyph": "01",
    },
    {
        "slug": "how-to-fix-mouse-double-clicking",
        "title": "How to Fix a Mouse That Double Clicks",
        "cat": "Troubleshooting",
        "date": "2026-11-27",
        "excerpt": "A worn switch is the usual cause. Here are the checks and fixes that work, from cleaning the contact to replacing the microswitch.",
        "glyph": "02",
    },
    {
        "slug": "why-is-my-mouse-lagging",
        "title": "Why Is My Mouse Lagging",
        "cat": "Troubleshooting",
        "date": "2026-11-27",
        "excerpt": "Stutter and delay come from a handful of common sources. Work through the pointer, polling and connection checks to find the real cause.",
        "glyph": "03",
    },
    {
        "slug": "what-is-polling-rate-on-a-mouse",
        "title": "What Is Polling Rate on a Mouse",
        "cat": "Mouse Basics",
        "date": "2026-11-27",
        "excerpt": "Polling rate is how often a mouse reports its position. Learn what 125 Hz and 1000 Hz mean and when a higher number actually helps.",
        "glyph": "04",
    },
]

TOOLS = [
    ("mouse-dpi-checker", "DPI Checker", "Measure your real mouse DPI using a bank card or a sheet of paper as a reference.", "DPI"),
    ("mouse-polling-rate-checker", "Polling Rate Test", "See how often your mouse reports movement, measured from real input events.", "Hz"),
    ("mouse-wheel-tester", "Scroll Wheel Test", "Check that every scroll step registers and that the wheel is not skipping.", "SC"),
    ("edpi-calculator", "eDPI Calculator", "Multiply DPI by in game sensitivity to keep your aim consistent across mice.", "eD"),
    ("mouse-latency-test", "Latency Test", "Estimate the delay between a click and the on screen response in your browser.", "MS"),
    ("double-click-test", "Double Click Test", "Find out whether a switch is registering two clicks from a single press.", "2X"),
    ("clicks-per-minute-test", "Clicks Per Minute", "Count left button clicks in a five second round and see the rate scaled to a full minute.", "CP"),
    ("mouse-accuracy-test", "Accuracy Test", "Practice precise pointing with a live target and review how close your clicks land.", "AC"),
    ("right-click-cps-test", "Right Click CPS", "A speed test dedicated to the right mouse button with a clean live readout.", "RC"),
    ("psa-method-calculator", "PSA Method Calculator", "Work out a consistent sensitivity using the PSA method used by FPS players.", "PS"),
]

# SEO meta (title, description) for the tool library and each tool page.
# Keyed by slug; "__tool_index__" is the /tool/ collection page.
# These only affect <title> and <meta description>; visible page copy and
# structured data keep using the original TOOLS descriptions.
SEO_META = {
    "mouse-dpi-checker": (
        "Mouse DPI Checker : Test Your True Sensor DPI Online Free (2026)",
        "Measure your real mouse DPI and CPI instantly in your browser. Compare actual sensor accuracy against driver settings with our free online mouse DPI checker."),
    "mouse-polling-rate-checker": (
        "Mouse Polling Rate Test : Check Real:Time Mouse Hz Online Free",
        "Test your mouse polling rate in Hz with a live response graph. Measure report speed from 125Hz to 8000Hz and eliminate input lag for smoother gaming control."),
    "psa-method-calculator": (
        "PSA Method Calculator : Find Your Perfect FPS Mouse Sensitivity",
        "Use our free PSA Method Calculator to find your ideal mouse sensitivity in 7 easy steps. Dial in pinpoint aim for Valorant, CS2, and Apex Legends in minutes."),
    "mouse-wheel-tester": (
        "Scroll Wheel Test : Check Mouse Wheel Jitter & Speed Online",
        "Test your mouse scroll wheel online to detect jitter, reverse scrolling, and encoder glitches. Measure vertical scroll speed instantly with zero downloads."),
    "edpi-calculator": (
        "eDPI Calculator : Find Your True Effective Mouse Sensitivity",
        "Calculate your exact eDPI instantly by entering your mouse DPI and in:game sensitivity. Compare settings across FPS games and optimize your aim precision."),
    "mouse-latency-test": (
        "Mouse Latency Test : Measure Click Delay & Input Lag in ms",
        "Check your mouse click latency and input lag down to the millisecond. Run an instant browser:based response test to spot hardware delays and boost reaction."),
    "double-click-test": (
        "Double Click Test : Detect Faulty Mouse Switch Bounce Online",
        "Check if your mouse is double clicking unintentionally. Test left, right, middle, and side buttons in real time to catch worn switches and bounce faults."),
    "clicks-per-minute-test": (
        "Clicks Per Minute Test : 60:Second Click Speed Challenge Online",
        "How many times can you click in 60 seconds? Take our free Clicks Per Minute test, track your live CPM and CPS score, and challenge the clicking speed record."),
    "mouse-accuracy-test": (
        "Mouse Accuracy Test \u2013 Online Click Precision & Aim Training",
        "Take a free mouse accuracy test in your browser. Click targets as close to the centre as you can and track your hits, shots and average precision score live."),
    "right-click-cps-test": (
        "Right Click CPS Tester : Check Your Right:Button Click Speed",
        "Measure how fast you can right:click per second with our free Right Click CPS Tester. Choose custom time modes, view live graphs, and master jitter clicking."),
    "__tool_index__": (
        "Mouse Tester : Test All Mouse Buttons, Scroll & Clicks Online",
        "Run a complete online mouse diagnostic in seconds. Test left, right, middle, and side buttons, verify scroll wheel response, and detect double:click faults."),
}

# Related tools shown at the foot of every tool page. Each entry lists three
# slugs chosen for topical overlap. Every tool is recommended at least twice
# across the whole set. Validated by check_related_coverage() at build time.
RELATED_TOOLS = {
    "mouse-dpi-checker":          ["edpi-calculator", "psa-method-calculator", "mouse-accuracy-test"],
    "mouse-polling-rate-checker": ["mouse-latency-test", "double-click-test", "mouse-accuracy-test"],
    "mouse-wheel-tester":         ["double-click-test", "clicks-per-minute-test", "right-click-cps-test"],
    "edpi-calculator":            ["mouse-dpi-checker", "psa-method-calculator", "mouse-accuracy-test"],
    "mouse-latency-test":         ["mouse-polling-rate-checker", "double-click-test", "mouse-accuracy-test"],
    "double-click-test":          ["mouse-wheel-tester", "right-click-cps-test", "clicks-per-minute-test"],
    "clicks-per-minute-test":     ["right-click-cps-test", "double-click-test", "mouse-wheel-tester"],
    "mouse-accuracy-test":        ["mouse-dpi-checker", "mouse-polling-rate-checker", "mouse-latency-test"],
    "right-click-cps-test":       ["clicks-per-minute-test", "double-click-test", "mouse-wheel-tester"],
    "psa-method-calculator":      ["edpi-calculator", "mouse-dpi-checker", "mouse-accuracy-test"],
}

def check_related_coverage():
    from collections import Counter
    meta = {s: (n, d, g) for s, n, d, g in TOOLS}
    counts = Counter()
    for owner, recs in RELATED_TOOLS.items():
        assert owner in meta, "unknown source tool: " + owner
        assert len(recs) == 3, "expected 3 related tools for " + owner
        assert len(set(recs)) == 3, "duplicate recommendation in " + owner
        assert owner not in recs, "self recommendation in " + owner
        for r in recs:
            assert r in meta, "unknown recommended tool: " + r
            counts[r] += 1
    for slug in meta:
        assert counts[slug] >= 2, "tool recommended fewer than twice: " + slug + " (" + str(counts[slug]) + ")"
    return counts

# ---------------------------------------------------------------------------
# Shared components
# ---------------------------------------------------------------------------
def favicon():
    return '<link rel="icon" type="image/png" href="/assets/img/favicon.png">'

def asset_stamp(rel_path):
    """Short content hash for a stylesheet or script URL.

    The stylesheet is served with a four hour fresh window, so a returning
    visitor keeps the old copy after a deploy and reports a change that is
    already live as missing. Stamping the URL with the file's own hash gives
    every edit a new address, which sidesteps the cache without depending on
    a manual version bump.
    """
    full = os.path.join(ROOT, rel_path.lstrip("/").replace("/", os.sep))
    try:
        with open(full, "rb") as f:
            return hashlib.md5(f.read()).hexdigest()[:8]
    except OSError:
        return "0"

def head(title, desc, path, extra="", body_attr=""):
    url = DOMAIN + path
    og_type = "website"
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="{og_type}">
<meta name="twitter:card" content="summary_large_image">
{favicon()}
<meta name="theme-color" content="#F8F6F1">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Semi+Condensed:wght@600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/style.css?v={asset_stamp("/assets/css/style.css")}">
{extra}
</head>
<body{body_attr}>'''

def logo():
    return f'''<a class="brand" href="/" aria-label="MouseClickTest home">
<img src="/assets/img/favicon.png" alt="">
<span class="brand-name">mouse<b>click</b>test</span>
</a>'''

def header(active):
    def cls(name):
        return ' class="active"' if active == name else ""

    # Blog dropdown: a fixed set of four guides plus a link to the collection.
    blog_items = "".join(
        f'<a class="dd-item" href="/blog/{p["slug"]}/">{html.escape(p["title"])}</a>'
        for p in BLOG_POSTS[:4])
    # Tools dropdown: all ten tools arranged in two columns.
    tool_items = "".join(
        f'<a class="dd-item" href="/tool/{s}/">{html.escape(n)}</a>'
        for s, n, d, g in TOOLS)

    return f'''<header class="site-header">
<div class="wrap header-inner">
{logo()}
<button class="menu-btn" aria-label="Toggle menu" aria-expanded="false"><span></span><span></span><span></span></button>
<nav class="nav" id="primary-nav" aria-label="Main navigation">
<div class="nav-drop">
<a href="/blog/"{cls('blog')}>Blog <span class="caret" aria-hidden="true"></span></a>
<div class="dropdown dropdown-wide">
<div class="dd-label">Popular guides</div>
{blog_items}
<a class="dd-all" href="/blog/">Read the blog <span aria-hidden="true">&rarr;</span></a>
</div>
</div>
<div class="nav-drop">
<a href="/tool/"{cls('tool')}>Tools <span class="caret" aria-hidden="true"></span></a>
<div class="dropdown dropdown-tools">
<div class="dd-label">All tools</div>
<div class="dd-grid">{tool_items}</div>
<a class="dd-all" href="/tool/">See all tools <span aria-hidden="true">&rarr;</span></a>
</div>
</div>
<div class="nav-more">
<button type="button" aria-haspopup="true">More <span class="caret" aria-hidden="true"></span></button>
<div class="dropdown">
<a href="/about-us/">About Us</a>
<a href="/privacy/">Privacy Policy</a>
<a href="/contact-us/">Contact Us</a>
<a href="/terms/">Terms</a>
</div>
</div>
</nav>
</div>
</header>'''

def breadcrumb(items):
    # items: list of (label, path or None). Last item is current.
    li = []
    for label, path in items:
        if path:
            li.append(f'<li><a href="{path}">{html.escape(label)}</a></li>')
        else:
            li.append(f'<li><span aria-current="page">{html.escape(label)}</span></li>')
    return f'''<div class="crumbs"><div class="wrap"><ol aria-label="Breadcrumb">
{"".join(li)}
</ol></div></div>'''

def footer(body_scripts=""):
    js_main = asset_stamp("/assets/js/main.js")
    # Footer tools column: all ten tool pages in two columns.
    tool_links = "".join(
        f'<li><a href="/tool/{s}/">{html.escape(n)}</a></li>'
        for s, n, d, g in TOOLS)
    # Footer guides column: the blog posts themselves, not just the index.
    guide_links = "".join(
        f'<li><a href="/blog/{p["slug"]}/">{html.escape(p["title"])}</a></li>'
        for p in BLOG_POSTS)
    return f'''<footer class="site-footer">
<div class="wrap">
<div class="footer-brand">
{logo()}
<p>A practical mouse test and buying guide site. Measure your setup in the browser and read clear guides on sensitivity, polling rate and choosing a mouse.</p>
</div>
<div class="footer-grid">
<div class="footer-col footer-tools">
<h4>Tools</h4>
<ul>{tool_links}</ul>
</div>
<div class="footer-col">
<h4>Guides</h4>
<ul>
{guide_links}
</ul>
</div>
<div class="footer-col">
<h4>More</h4>
<ul>
<li><a href="/about-us/">About Us</a></li>
<li><a href="/faq/">FAQ</a></li>
<li><a href="/contact-us/">Contact Us</a></li>
<li><a href="/privacy/">Privacy Policy</a></li>
<li><a href="/terms/">Terms</a></li>
</ul>
</div>
</div>
<div class="footer-bottom">
<span>&copy; <span id="year">2026</span> MouseClickTest. All rights reserved.</span>
<span><a href="mailto:{EMAIL}">{EMAIL}</a></span>
</div>
</div>
</footer>
<script src="/assets/js/main.js?v={js_main}"></script>
{body_scripts}
</body>
</html>'''

def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "</script>"

def breadcrumb_ld(items):
    # items: (name, path) where path is relative like "/blog/"
    els = []
    for i, (name, path) in enumerate(items, 1):
        els.append({"@type": "ListItem", "position": i, "name": name, "item": DOMAIN + path})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": els}

def web_page_ld(name, desc, path):
    return {"@context": "https://schema.org", "@type": "WebPage", "name": name,
            "description": desc, "url": DOMAIN + path,
            "publisher": {"@type": "Organization", "name": "MouseClickTest"}}

# ---------------------------------------------------------------------------
# Heading case normalisation.
# Every visible h1 to h4, plus the <summary> line of a collapsible FAQ item,
# is rewritten to title case so a heading never drifts into sentence case.
# Small words stay lower case unless they open or close a heading, acronyms
# and product names keep their own casing, and a word that follows a colon is
# always capitalised. Inline markup such as a line break or a highlight span is
# walked through rather than skipped, so those headings normalise too.
# ---------------------------------------------------------------------------
TITLE_UPPER = {"DPI", "CPI", "CPS", "PSA", "eDPI", "USB", "FPS", "CS2", "FOV", "RGB", "IPS"}
TITLE_LOWER = {"a", "an", "the", "and", "but", "or", "nor", "for", "so", "yet",
               "at", "by", "in", "of", "on", "to", "up", "as", "off", "out", "via"}

def _tc_core(core):
    if core in TITLE_UPPER:
        return core
    if len(core) > 1 and core.isupper():
        return core
    return core[0].upper() + core[1:]

def _tc_word(word):
    match = re.match(r"^([(\"'“‘]*)(.*?)([)\"'”’.,:;?!]*)$", word)
    if not match:
        return word
    pre, core, post = match.group(1), match.group(2), match.group(3)
    if not core:
        return word
    if "/" in core:
        core = "/".join(_tc_core(p) for p in core.split("/") if p)
    else:
        core = _tc_core(core)
    return pre + core + post

def title_case(text):
    words = text.split(" ")
    last = len(words) - 1
    out = []
    for i, word in enumerate(words):
        plain = word.lower().strip(".,:;?!()\"'")
        opens = i == 0
        closes = i == last
        after_colon = i > 0 and words[i - 1].rstrip().endswith(":")
        if opens or closes or after_colon:
            out.append(_tc_word(word))
        elif plain in TITLE_LOWER:
            out.append(word.lower())
        else:
            out.append(_tc_word(word))
    return " ".join(out)

def _tc_tokens(text):
    """Split a run of text into (leading space, word, trailing space) triples."""
    return re.findall(r"(\s*)(\S+)(\s*)", text)

def _tc_apply_words(inner):
    """Title case the words of a heading body while leaving inline tags intact.

    Text is walked in document order so a small word is judged by its real
    position in the heading, not by its position inside one text node.
    """
    pieces = re.split(r"(<[^>]+>)", inner)
    words = []          # (piece index, match index) in reading order
    parsed = []         # per piece: list of triples, or None for tags
    for idx, piece in enumerate(pieces):
        if piece.startswith("<"):
            parsed.append(None)
            continue
        triples = _tc_tokens(piece)
        parsed.append(triples)
        for j, (_, word, _) in enumerate(triples):
            if html.unescape(word).strip():
                words.append((idx, j))
    total = len(words)
    if not total:
        return inner
    # Map (piece, match) to its ordinal among real words.
    ordinals = {key: n for n, key in enumerate(words)}

    def format_word(ordinal, word):
        word = html.unescape(word)      # work on real characters, escape once at the end
        plain = word.lower().strip(".,:;?!()\"'")
        opens = ordinal == 0
        closes = ordinal == total - 1
        after_colon = False
        if ordinal > 0:
            prev_piece, prev_j = words[ordinal - 1]
            prev_triples = parsed[prev_piece]
            prev_word = prev_triples[prev_j][1]
            after_colon = prev_word.rstrip().endswith(":")
        if opens or closes or after_colon:
            return _tc_word(word)
        if plain in TITLE_LOWER:
            return word.lower()
        return _tc_word(word)

    out = []
    for idx, piece in enumerate(pieces):
        triples = parsed[idx]
        if triples is None:
            out.append(piece)
            continue
        buf = []
        for j, (lead, word, trail) in enumerate(triples):
            if html.unescape(word).strip():
                buf.append(lead + html.escape(format_word(ordinals[(idx, j)], word)) + trail)
            else:
                buf.append(lead + word + trail)
        out.append("".join(buf))
    return "".join(out)

def apply_title_case(markup):
    def rewrite(match):
        tag, attrs, inner = match.group(1), match.group(2), match.group(3)
        if not html.unescape(re.sub(r"<[^>]+>", "", inner)).strip():
            return match.group(0)
        return "<" + tag + attrs + ">" + _tc_apply_words(inner) + "</" + tag + ">"
    markup = re.sub(r"<(h[1-4])([^>]*)>(.*?)</\1>", rewrite, markup, flags=re.S)

    # FAQ questions are headings in everything but markup. Case them the same
    # way so a fold label never reads as a stray sentence.
    def rewrite_summary(match):
        inner = match.group(1)
        if not html.unescape(re.sub(r"<[^>]+>", "", inner)).strip():
            return match.group(0)
        return "<summary>" + _tc_apply_words(inner) + "</summary>"
    return re.sub(r"<summary>(.*?)</summary>", rewrite_summary, markup, flags=re.S)

def page(title, desc, path, active, crumbs, body, extra_head="", body_attr="", body_scripts=""):
    markup = header(active) + breadcrumb(crumbs) + body + footer(body_scripts)
    return head(title, desc, path, extra=extra_head, body_attr=body_attr) + apply_title_case(markup)

# ---------------------------------------------------------------------------
# Sitemap generator
# ---------------------------------------------------------------------------
def build_sitemap():
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path, date in FIRST_PUBLISHED.items():
        loc = DOMAIN + path
        pr = PRIORITY.get(path, 0.6)
        lines.append("  <url>")
        lines.append(f"    <loc>{loc}</loc>")
        lines.append(f"    <lastmod>{date}</lastmod>")
        lines.append(f"    <priority>{pr:.1f}</priority>")
        lines.append("  </url>")
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"

ROBOTS = f'''User-agent: *
Allow: /

Sitemap: {DOMAIN}/sitemap.xml
'''

# ---------------------------------------------------------------------------
# Page builders
# ---------------------------------------------------------------------------
def build_home():
    title = "Mouse Test and Buying Guides | MouseClickTest"
    desc = "Test your mouse in the browser and read practical guides on DPI, polling rate, sensitivity and the best gaming mice. No downloads and nothing uploaded."
    crumbs = [("Home", None)]
    body = f'''<main>
<section class="hero"><div class="wrap"><div class="hero-grid">
<div>
<span class="eyebrow">Browser based mouse tools</span>
<h1>Know your mouse.<br><span class="accent">Play with confidence.</span></h1>
<p class="lede">A focused collection of <strong>mouse tests and buying guides</strong>. Measure clicks, polling rate and DPI right in your browser, then use our guides to choose the right gear. Nothing is uploaded and no install is needed.</p>
<div class="btn-row">
<a class="btn btn-primary" href="/tool/">Explore all tools</a>
<a class="btn btn-ghost" href="/blog/">Read the blog</a>
</div>
</div>
<div class="instrument" aria-label="Live click speed test">
<div class="instrument-head">
<span class="instrument-title">Live click test</span>
<span class="live-dot">ready</span>
</div>
<div class="test-screen" id="test-screen" role="button" tabindex="0" aria-label="Click area for the click speed test">
<span class="test-hint" id="test-hint">Click anywhere in this box to start a <b>5 second</b> round.</span>
</div>
<div class="readouts">
<div class="readout"><span class="k">Clicks</span><span class="v" id="r-clicks">0</span></div>
<div class="readout"><span class="k">Speed</span><span class="v" id="r-cps">--<small> cps</small></span></div>
<div class="readout"><span class="k">Time</span><span class="v" id="r-timer">0.0<small> s</small></span></div>
</div>
</div>
</div></div></section>

<section class="section"><div class="wrap">
<div class="section-head">
<span class="kicker">Test your setup</span>
<h2>Tools that answer real questions</h2>
<p>Each tool runs locally in your browser and shows the number behind the result, so you can check the claim instead of trusting it.</p>
</div>
<div class="grid-3">
{''.join(f'''<a class="tool-card" href="/tool/{s}/">
<span class="glyph">{g}</span>
<h3>{html.escape(n)}</h3>
<p>{html.escape(d)}</p>
<span class="go">Open tool <span aria-hidden="true">&rarr;</span></span>
</a>''' for s, n, d, g in TOOLS[:6])}
</div>
<div style="margin-top:1.5rem"><a class="btn btn-ghost" href="/tool/">See all {len(TOOLS)} tools</a></div>
</div></section>

<section class="section"><div class="wrap">
<div class="section-head">
<span class="kicker">From the blog</span>
<h2>Buying guides and fixes</h2>
<p>Short, practical articles on mouse sensitivity, troubleshooting and picking a mouse that fits your hand and your game.</p>
</div>
<div class="grid-3">
{''.join(f'''<article class="post-card">
<div class="post-thumb">{p['glyph']}</div>
<div class="post-body">
<div class="post-meta"><span class="cat">{html.escape(p['cat'])}</span><span>{p['date']}</span></div>
<h3><a href="/blog/{p['slug']}/">{html.escape(p['title'])}</a></h3>
<p>{html.escape(p['excerpt'])}</p>
<span class="more">Read article &rarr;</span>
</div>
</article>''' for p in BLOG_POSTS[:3])}
</div>
<div style="margin-top:1.5rem"><a class="btn btn-ghost" href="/blog/">More articles</a></div>
</div></section>

<section class="section"><div class="wrap">
<div class="section-head">
<span class="kicker">Why this site</span>
<h2>Measure first, then decide</h2>
<p>Three things shape every page here. Tests stay on your device, results show the numbers behind them and guides turn a reading into a clear next step.</p>
</div>
<div class="features">
<div class="feature"><span class="n">01 / LOCAL</span><h3>Runs in your browser</h3><p>Every test uses your own input device. Nothing is recorded, stored or sent to a server.</p></div>
<div class="feature"><span class="n">02 / CLEAR</span><h3>Numbers you can verify</h3><p>Readouts show the measurement behind each result, with plain language on what it means.</p></div>
<div class="feature"><span class="n">03 / USEFUL</span><h3>Guides that help</h3><p>From double clicking to DPI and polling rate, our guides turn a test result into a next step.</p></div>
</div>
</div></section>

<section class="cta-band"><div class="wrap inner">
<div class="cta-copy"><div class="cta-title">Ready to test your mouse?</div><p>Pick a tool and get a reading in seconds.</p></div>
<a class="btn btn-primary" href="/tool/">Open the tool library</a>
</div></section>
</main>'''
    ld_blocks = ld({"@context": "https://schema.org", "@type": "WebSite", "name": "MouseClickTest",
                    "url": DOMAIN, "description": desc,
                    "publisher": {"@type": "Organization", "name": "MouseClickTest"}})
    return page(title, desc, "/", "home", crumbs, body, ld_blocks)

def build_blog():
    title = "Mouse Buying Guides and Tips | MouseClickTest Blog"
    desc = "Read practical mouse guides on the best wireless gaming mice, double clicking, pointer lag and polling rate. Clear advice backed by real measurements."
    crumbs = [("Home", "/"), ("Blog", None)]

    # Categories drive the client side filter pills.
    def cat_key(cat):
        return {"Buying Guide": "buying", "Troubleshooting": "fixing",
                "Mouse Basics": "basics"}.get(cat, "other")

    # Featured block: one large card and two compact side cards.
    feat, *rest = BLOG_POSTS
    feat_card = f'''<a class="feat-card" href="/blog/{feat['slug']}/">
<span class="fc-media"><span class="fc-thumb">{feat['glyph']}</span></span>
<span class="fc-body">
<span class="post-tag">{html.escape(feat['cat'])}</span>
<h3>{html.escape(feat['title'])}</h3>
<p>{html.escape(feat['excerpt'])}</p>
<span class="post-meta"><span>{feat['date']}</span><span aria-hidden="true">&#183;</span><span>Guide</span></span>
</span>
</a>'''
    side_cards = "".join(f'''<a class="mini-card" href="/blog/{p['slug']}/">
<span class="post-tag">{html.escape(p['cat'])}</span>
<h3>{html.escape(p['title'])}</h3>
<p>{html.escape(p['excerpt'])}</p>
<span class="post-meta"><span>{p['date']}</span><span aria-hidden="true">&#183;</span><span>Guide</span></span>
</a>''' for p in rest[:2])

    # Filterable grid below. Every card carries a data-cat for the filter.
    cards = "".join(f'''<a class="bcard" href="/blog/{p['slug']}/" data-cat="{cat_key(p['cat'])}" data-title="{html.escape(p['title'].lower())}">
<span class="bc-media"><span class="bc-thumb">{p['glyph']}</span></span>
<span class="bc-body">
<span class="post-tag">{html.escape(p['cat'])}</span>
<h3>{html.escape(p['title'])}</h3>
<p>{html.escape(p['excerpt'])}</p>
<span class="post-meta"><span>{p['date']}</span><span aria-hidden="true">&#183;</span><span>Guide</span></span>
</span>
</a>''' for p in BLOG_POSTS)

    pills = '''<button class="bf-pill is-active" data-cat="all" type="button">All Guides</button>
<button class="bf-pill" data-cat="buying" type="button">Buying</button>
<button class="bf-pill" data-cat="fixing" type="button">Troubleshooting</button>
<button class="bf-pill" data-cat="basics" type="button">Mouse Basics</button>'''

    body = f'''<main>
<section class="page-hero"><div class="wrap">
<span class="kicker"><i aria-hidden="true">&#9733;</i> The MouseClickTest blog</span>
<h1>Guides for a better mouse setup</h1>
<p class="sub">Buying advice, troubleshooting steps and plain language explanations of the settings that affect how your mouse feels. Every guide is written to be used, not just read.</p>
<div class="hero-pills">
<span class="pill">{len(BLOG_POSTS)} guides</span>
<span class="pill">Free to read</span>
<span class="pill">No sign up</span>
</div>
</div></section>

<section class="section"><div class="wrap">
<h2 class="section-title">Top picks</h2>
<div class="must-reads">
{feat_card}
<div class="mr-side">{side_cards}</div>
</div>
</div></section>

<section class="section section-soft" id="latest-guides"><div class="wrap">
<h2 class="section-title">Latest guides</h2>
<div class="blog-filter">
<label class="bf-search">
<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"></circle><path d="M16.5 16.5 21 21"></path></svg>
<input id="blog-search" type="search" placeholder="Search guides" aria-label="Search guides">
</label>
<div class="bf-pills" role="group" aria-label="Filter by topic">{pills}</div>
</div>
<div class="blog-grid" id="blog-grid">{cards}</div>
<p class="blog-empty" id="blog-empty" hidden>No guides match your search. Try a different word.</p>
</div></section>

<section class="cta-band"><div class="wrap inner">
<div class="cta-copy"><div class="cta-title">Want to measure instead of read?</div><p>Our browser tools give you a reading in seconds.</p></div>
<a class="btn btn-primary" href="/tool/">Browse tools</a>
</div></section>
</main>'''
    itemlist = {"@context": "https://schema.org", "@type": "ItemList",
                "itemListElement": [
                    {"@type": "ListItem", "position": i,
                     "item": {"@type": "Article", "name": p["title"], "url": DOMAIN + "/blog/" + p["slug"] + "/",
                              "datePublished": p["date"]}}
                    for i, p in enumerate(BLOG_POSTS, 1)]}
    ld_blocks = (ld(breadcrumb_ld([("Home", "/"), ("Blog", "/blog/")]))
                 + ld(web_page_ld("Mouse Buying Guides and Tips", desc, "/blog/"))
                 + ld(itemlist))
    return page(title, desc, "/blog/", "blog", crumbs, body, ld_blocks,
                body_scripts='<script src="/assets/js/listing.js?v=' + asset_stamp("/assets/js/listing.js") + '"></script>')

def build_tool():
    title = "Free Mouse Test Tools Online | MouseClickTest"
    desc = "A free set of mouse tests you can run in the browser. Check DPI, polling rate, click speed, double clicking, scroll wheels and sensitivity with no install."
    crumbs = [("Home", "/"), ("Tools", None)]
    cards = "".join(f'''<a class="tool-card" href="/tool/{s}/">
<span class="glyph">{g}</span>
<h3>{html.escape(n)}</h3>
<p>{html.escape(d)}</p>
<span class="go">Open tool <span aria-hidden="true">&rarr;</span></span>
</a>''' for s, n, d, g in TOOLS)
    body = f'''<main>
<section class="page-hero"><div class="wrap">
<span class="kicker"><i aria-hidden="true">&#9733;</i> Free browser tools</span>
<h1>Test every part of your mouse</h1>
<p class="sub">Pick a tool below to measure a specific behaviour. Every test runs locally in your browser, needs no download and keeps your input on your device.</p>
<div class="hero-pills">
<span class="pill">{len(TOOLS)} tools</span>
<span class="pill">No sign up</span>
<span class="pill">Browser only</span>
</div>
</div></section>

<section class="section"><div class="wrap">
<h2 class="section-title">Click speed and buttons</h2>
<div class="tool-grid">{cards}</div>
</div></section>
<section class="cta-band"><div class="wrap inner">
<div class="cta-copy"><div class="cta-title">Not sure where to start?</div><p>Read a guide to learn what each measurement means.</p></div>
<a class="btn btn-primary" href="/blog/">Visit the blog</a>
</div></section>
</main>'''
    itemlist = {"@context": "https://schema.org", "@type": "ItemList",
                "itemListElement": [
                    {"@type": "ListItem", "position": i,
                     "item": {"@type": "SoftwareApplication", "name": n, "url": DOMAIN + "/tool/" + s + "/",
                              "applicationCategory": "UtilitiesApplication"}}
                    for i, (s, n, d, g) in enumerate(TOOLS, 1)]}
    ld_blocks = (ld(breadcrumb_ld([("Home", "/"), ("Tools", "/tool/")]))
                 + ld(web_page_ld("Free Mouse Test Tools Online", desc, "/tool/"))
                 + ld(itemlist))
    seo_title, seo_desc = SEO_META["__tool_index__"]
    return page(seo_title, seo_desc, "/tool/", "tool", crumbs, body, ld_blocks)

def build_about():
    title = "About Us | MouseClickTest"
    desc = "Learn why MouseClickTest exists, what you can do with our mouse tests and guides, and how we are different from generic speed test sites."
    crumbs = [("Home", "/"), ("About Us", None)]
    body = f'''<main>
<div class="page-head wrap"><span class="kicker">About us</span><h1>Why we built MouseClickTest</h1>
<p class="sub">A small, focused site for people who care how their mouse actually performs.</p></div>
<section class="section" style="border-top:0;padding-top:1rem"><div class="wrap"><div class="prose">
<h2>The problem we saw</h2>
<p>Buying a mouse is confusing. Spec sheets list DPI, polling rate, sensor names and switch ratings, but none of that tells you how a mouse feels in your hand or whether your current one is behaving correctly. When something goes wrong, the advice online is often a mix of guesses and outdated forum posts.</p>
<h2>What you can do here</h2>
<p>MouseClickTest brings the measurement and the explanation into one place. You can run a browser based test to see what your mouse is really doing, then read a guide that explains the result and what to do next.</p>
<ul>
<li>Measure click speed, polling rate, DPI and scroll behaviour with simple tools.</li>
<li>Find step by step fixes for double clicking, pointer lag and other common faults.</li>
<li>Compare buying options with guides that explain the tradeoffs in plain language.</li>
</ul>
<h2>How we are different</h2>
<p>We show the numbers behind each result and say when a reading is not reliable. Tests run locally in your browser, so nothing is uploaded and there is no account to create. Our guides are written to answer a specific question, not to fill a page with keywords.</p>
<div class="note"><strong>Questions or feedback?</strong> Write to <a href="mailto:{EMAIL}">{EMAIL}</a>. We read every message.</div>
</div></section></main>'''
    ld_blocks = ld(breadcrumb_ld([("Home", "/"), ("About Us", "/about-us/")])) + ld(web_page_ld("About Us", desc, "/about-us/"))
    return page(title, desc, "/about-us/", "more", crumbs, body, ld_blocks)

def build_privacy():
    title = "Privacy Policy | MouseClickTest"
    desc = "How MouseClickTest handles data. Our browser tools run locally and do not upload your input. Read the full privacy policy."
    crumbs = [("Home", "/"), ("Privacy Policy", None)]
    body = f'''<main>
<div class="page-head wrap"><span class="kicker">Legal</span><h1>Privacy Policy</h1>
<p class="sub">Last updated {TODAY}.</p></div>
<section class="section" style="border-top:0;padding-top:1rem"><div class="wrap"><div class="prose">
<p>MouseClickTest is a free informational site. This policy explains what information is involved when you use it.</p>
<h2>Your input stays on your device</h2>
<p>Every mouse test on this site runs in your browser. Your clicks, movement, timing results and device behaviour are processed locally and are never uploaded to a server. We do not store your test results.</p>
<h2>What we collect</h2>
<p>We do not ask you to create an account and we do not require personal information to use any tool. Basic anonymous traffic statistics may be used to understand which pages are visited, and these figures are aggregated rather than tied to you.</p>
<h2>Cookies</h2>
<p>We do not use advertising or tracking cookies on this site. Third party services such as web fonts may set their own technical requests when a page loads.</p>
<h2>Links to other sites</h2>
<p>Our guides may link to other websites. We are not responsible for the privacy practices of those sites and encourage you to read their policies.</p>
<h2>Contact</h2>
<p>If you have a question about this policy, email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
</div></section></main>'''
    ld_blocks = ld(breadcrumb_ld([("Home", "/"), ("Privacy Policy", "/privacy/")])) + ld(web_page_ld("Privacy Policy", desc, "/privacy/"))
    return page(title, desc, "/privacy/", "more", crumbs, body, ld_blocks)

def build_terms():
    title = "Terms of Use | MouseClickTest"
    desc = "The terms for using MouseClickTest. Free browser tools and guides provided as is, with no warranty. Read the full terms of use."
    crumbs = [("Home", "/"), ("Terms", None)]
    body = f'''<main>
<div class="page-head wrap"><span class="kicker">Legal</span><h1>Terms of Use</h1>
<p class="sub">Last updated {TODAY}.</p></div>
<section class="section" style="border-top:0;padding-top:1rem"><div class="wrap"><div class="prose">
<p>By using MouseClickTest you agree to the terms below. If you do not agree, please do not use the site.</p>
<h2>Free use</h2>
<p>The tools and articles on this site are provided free of charge for personal use. You may read the guides and run the tests for any lawful purpose.</p>
<h2>Results are estimates</h2>
<p>Browser based measurements depend on your hardware, operating system and browser. Results are estimates for reference and are not a formal benchmark. Do not rely on a single reading for critical decisions.</p>
<h2>No warranty</h2>
<p>The site and its content are provided as is. We do not guarantee that every tool works on every device and we are not liable for any loss arising from the use of the information here.</p>
<h2>Content use</h2>
<p>You may link to our pages. Copying substantial portions of our written guides without permission is not allowed.</p>
<h2>Changes</h2>
<p>We may update these terms from time to time. The current version is always shown on this page.</p>
<h2>Contact</h2>
<p>Questions about these terms can be sent to <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
</div></section></main>'''
    ld_blocks = ld(breadcrumb_ld([("Home", "/"), ("Terms", "/terms/")])) + ld(web_page_ld("Terms of Use", desc, "/terms/"))
    return page(title, desc, "/terms/", "more", crumbs, body, ld_blocks)

def build_contact():
    title = "Contact Us | MouseClickTest"
    desc = "Get in touch with MouseClickTest. Send feedback, a correction request or a question about our mouse tests and guides."
    crumbs = [("Home", "/"), ("Contact Us", None)]
    body = f'''<main>
<div class="page-head wrap"><span class="kicker">Get in touch</span><h1>Contact Us</h1>
<p class="sub">Feedback, corrections and questions are all welcome. We read every message and reply when we can.</p></div>
<section class="section" style="border-top:0;padding-top:1rem"><div class="wrap"><div class="prose">
<h2>Email us</h2>
<p>For any enquiry about this site, use the address below. This is the only public contact address for MouseClickTest.</p>
<dl>
<div class="info-row"><dt>Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div>
<div class="info-row"><dt>Topic</dt><dd>Feedback, corrections, tool bugs and general questions</dd></div>
<div class="info-row"><dt>Reply time</dt><dd>We aim to respond within a few working days</dd></div>
</dl>
<div class="note"><strong>Reporting a bug?</strong> Tell us which tool you used, your browser and your operating system. That detail makes it much easier to reproduce and fix.</div>
<h2>Corrections</h2>
<p>If you spot an error in a guide or a misleading measurement, let us know. Accurate information matters more than being right, and we will correct published articles when the evidence supports it.</p>
</div></section></main>'''
    ld_blocks = ld(breadcrumb_ld([("Home", "/"), ("Contact Us", "/contact-us/")]))
    cp = {"@context": "https://schema.org", "@type": "ContactPage", "name": "Contact Us",
          "url": DOMAIN + "/contact-us/", "email": EMAIL}
    ld_blocks += ld(cp)
    return page(title, desc, "/contact-us/", "more", crumbs, body, ld_blocks)

def build_404():
    title = "Page Not Found | MouseClickTest"
    desc = "That page could not be found on MouseClickTest."
    crumbs = [("Home", "/"), ("404", None)]
    body = '''<main>
<div class="page-head wrap"><span class="kicker">404</span><h1>Page not found</h1>
<p class="sub">The page you were looking for is not here. It may have moved or is not published yet.</p>
<div class="btn-row" style="margin-top:1.5rem">
<a class="btn btn-primary" href="/">Go home</a>
<a class="btn btn-ghost" href="/tool/">Browse tools</a>
</div></div>
</main>'''
    return page(title, desc, "/404.html", "", crumbs, body)

# ---------------------------------------------------------------------------
# Tool detail pages
# ---------------------------------------------------------------------------
TOOL_KIND = {
    "mouse-dpi-checker": "dpi",
    "mouse-polling-rate-checker": "poll",
    "mouse-wheel-tester": "wheel",
    "edpi-calculator": "edpi",
    "mouse-latency-test": "latency",
    "double-click-test": "double",
    "clicks-per-minute-test": "cpm",
    "mouse-accuracy-test": "accuracy",
    "right-click-cps-test": "right",
    "psa-method-calculator": "psa",
}

TOOL_PANELS = {
"mouse-dpi-checker": '''<div class="instrument">
<div class="dpi-result">
<div class="dpi-result-top">
<div class="dpi-readout"><span class="dpi-readout-label">Measured DPI</span><span class="dpi-readout-value is-empty" id="r-dpi">&#8211;</span></div>
<span class="verdict warn" id="dpi-state">standby</span>
</div>
<details class="dpi-details">
<summary>View details</summary>
<div class="dpi-details-grid">
<div class="dpi-stat"><span class="k">Conditions</span><span class="v" id="r-cond">Bank card &#183; 85.6 mm</span></div>
<div class="dpi-stat"><span class="k">Runs</span><span class="v" id="r-runs">0</span></div>
<div class="dpi-stat"><span class="k">Horizontal DPI</span><span class="v" id="r-dpi-x">--</span></div>
<div class="dpi-stat"><span class="k">Vertical DPI</span><span class="v" id="r-dpi-y">--</span></div>
</div>
<div class="dpi-dev"><span class="k">Deviation</span><div class="bar"><i id="dpi-dev-bar" style="width:0%"></i></div><span class="dpi-dev-val" id="r-dev">--</span></div>
</details>
</div>
<div class="dpi-tool">
<div class="test-screen" id="dpi-box" role="button" tabindex="0" aria-label="Move your mouse across this area"><span class="test-hint" id="dpi-hint">Press start then move across a known length such as a bank card.</span></div>
<div class="field-row">
<div class="field"><label for="ref-preset">Reference object</label><select id="ref-preset"><option value="85.6">Bank card 85.6 mm</option><option value="297">A4 paper 297 mm</option><option value="0">Custom length</option></select></div>
<div class="field"><label for="ref-mm">Reference length in mm</label><input id="ref-mm" type="number" value="85.6" min="1"></div>
</div>
<div class="btn-row"><button class="btn btn-primary" id="btn-dpi-start">Start measuring</button></div>
</div>
<div class="dpi-steps">
<ol>
<li><strong>Choose a reference.</strong> Pick a bank card or a sheet of A4 paper, then set the matching length above.</li>
<li><strong>Start the run.</strong> Put the mouse at one edge and press Start measuring.</li>
<li><strong>Move in a straight line.</strong> Slide the mouse to the other edge, then press Stop measuring.</li>
<li><strong>Read your DPI.</strong> Your measured DPI appears in the box at the top of this card.</li>
</ol>
</div>
</div>''',
"mouse-polling-rate-checker": '''<div class="instrument">
<div class="instrument-head"><span class="instrument-title">Polling sample</span><span class="verdict warn" id="poll-verdict">ready</span></div>
<div class="test-screen" id="poll-box" role="button" tabindex="0" aria-label="Move your mouse across this area"><span class="test-hint" id="poll-hint">Press run then keep moving for 3 seconds.</span></div>
<div class="btn-row btn-center"><button class="btn btn-primary" id="btn-poll">Run a 3 second sample</button></div>
<div class="readouts">
<div class="readout"><span class="k">Reports per second</span><span class="v" id="r-hz">--</span></div>
<div class="readout"><span class="k">Events</span><span class="v" id="r-events">0</span></div>
<div class="readout"><span class="k">Window</span><span class="v" id="r-span">0.0<small> s</small></span></div>
</div></div>''',
"mouse-wheel-tester": '''<div class="instrument">
<div class="dpi-result">
<div class="dpi-result-top">
<div class="dpi-readout"><span class="dpi-readout-label">Total scroll steps</span><span class="dpi-readout-value" id="r-steps">0</span></div>
<span class="verdict warn" id="wheel-verdict">standby</span>
</div>
<details class="dpi-details">
<summary>View details</summary>
<div class="dpi-details-grid">
<div class="dpi-stat"><span class="k">Scroll up</span><span class="v" id="r-up">0</span></div>
<div class="dpi-stat"><span class="k">Scroll down</span><span class="v" id="r-down">0</span></div>
<div class="dpi-stat"><span class="k">Reverse jumps</span><span class="v" id="r-rev">0</span></div>
<div class="dpi-stat"><span class="k">Max delta</span><span class="v" id="r-delta">0</span></div>
</div>
</details>
</div>
<div class="dpi-tool">
<div class="test-screen" id="wheel-box" tabindex="0" role="button" aria-label="Scroll here"><span class="test-hint" id="wheel-hint">Scroll up and down inside this box. The page stays still while you test.</span></div>
<div class="btn-row"><button class="btn btn-ghost" id="btn-wheel">Reset counters</button></div>
</div>
<div class="dpi-steps">
<ol>
<li><strong>Scroll slowly down.</strong> Roll the wheel one notch at a time for about 20 notches and watch the counter climb.</li>
<li><strong>Scroll quickly down.</strong> Flick the wheel for a few seconds to expose skips that only show at speed.</li>
<li><strong>Repeat upwards.</strong> Run the same slow then fast pass in the opposite direction.</li>
<li><strong>Read the verdict.</strong> A healthy wheel counts every step in the right direction with no reverse jumps.</li>
</ol>
</div>
</div>''',
"edpi-calculator": '''<div class="instrument">
<div class="instrument-head"><span class="instrument-title">Sensitivity conversion</span><span class="live-dot">instant</span></div>
<div class="field-row">
<div class="field"><label for="in-dpi">Mouse DPI</label><input id="in-dpi" type="number" value="800" min="1"></div>
<div class="field"><label for="in-sens">In game sensitivity</label><input id="in-sens" type="number" value="1.5" min="0.01" step="0.01"></div>
</div>
<div class="readouts">
<div class="readout"><span class="k">eDPI</span><span class="v" id="r-edpi">--</span></div>
<div class="readout"><span class="k">CM per 360</span><span class="v" id="r-cm">--</span></div>
</div></div>''',
"mouse-latency-test": '''<div class="instrument">
<div class="dpi-result">
<div class="dpi-result-top">
<div class="dpi-readout"><span class="dpi-readout-label">Average click latency</span><span class="dpi-readout-value is-empty" id="r-avg">&#8211;</span></div>
<span class="verdict warn" id="lat-verdict">standby</span>
</div>
<details class="dpi-details">
<summary>View details</summary>
<div class="dpi-details-grid">
<div class="dpi-stat"><span class="k">Last sample</span><span class="v" id="r-lat">--</span></div>
<div class="dpi-stat"><span class="k">Best sample</span><span class="v" id="r-best">--</span></div>
<div class="dpi-stat"><span class="k">Samples</span><span class="v" id="r-samples">0</span></div>
<div class="dpi-stat"><span class="k">Spread</span><span class="v" id="r-spread">--</span></div>
</div>
</details>
</div>
<div class="dpi-tool">
<div class="test-screen" id="lat-box" role="button" tabindex="0" aria-label="Click here to measure click latency"><span class="test-hint" id="lat-hint">Click ten times at a steady pace. Each press records the wait until the next frame paints.</span></div>
<div class="btn-row"><button class="btn btn-ghost" id="btn-lat">Clear samples</button></div>
</div>
<div class="dpi-steps">
<ol>
<li><strong>Click ten times.</strong> Press the box at a natural rhythm rather than as fast as you can, so every sample is comparable.</li>
<li><strong>Wait for the average.</strong> The big figure updates after each press. Ignore the first two samples while the page settles.</li>
<li><strong>Keep the tab still.</strong> Close other tabs and pause background downloads, since a busy processor adds delay that is not your mouse.</li>
<li><strong>Read the verdict.</strong> Compare your average with the bands below the tool, then repeat the run to see whether it stays steady.</li>
</ol>
</div>
</div>''',
"double-click-test": '''<div class="instrument">
<div class="instrument-head"><span class="instrument-title">Click intervals</span><span class="verdict ok" id="dc-verdict">ready</span></div>
<div class="test-screen" id="dc-box" role="button" tabindex="0" aria-label="Click here"><span class="test-hint">Click at a normal pace. Short gaps may point to a worn switch.</span></div>
<div class="btn-row"><button class="btn btn-ghost" id="btn-dc">Reset</button></div>
<div class="readouts">
<div class="readout"><span class="k">Last gap</span><span class="v" id="r-gap">--</span></div>
<div class="readout"><span class="k">Very short gaps</span><span class="v" id="r-fast">0</span></div>
<div class="readout"><span class="k">Gaps measured</span><span class="v" id="r-total">0</span></div>
</div></div>''',
"clicks-per-minute-test": '''<div class="instrument">
<div class="instrument-head"><span class="instrument-title">Five second round</span><span class="live-dot">ready</span></div>
<div class="test-screen" id="cpm-box" role="button" tabindex="0" aria-label="Click here"><span class="test-hint" id="cpm-hint">Left click once to begin a 5 second round.</span></div>
<div class="readouts">
<div class="readout"><span class="k">Clicks per minute</span><span class="v" id="cpm-cps">--</span></div>
<div class="readout"><span class="k">Clicks</span><span class="v" id="cpm-total">0</span></div>
<div class="readout"><span class="k">Time</span><span class="v" id="cpm-span">0.0<small> s</small></span></div>
</div></div>''',
"mouse-accuracy-test": '''<div class="instrument">
<div class="instrument-head"><span class="instrument-title">Pointer accuracy</span><span class="live-dot">live</span></div>
<div class="test-screen" id="acc-box" role="button" tabindex="0" aria-label="Click the targets"><span class="test-hint">Click each target as precisely as you can.</span></div>
<div class="btn-row"><button class="btn btn-ghost" id="btn-acc">Start over</button></div>
<div class="readouts">
<div class="readout"><span class="k">Shots</span><span class="v" id="r-shots">0</span></div>
<div class="readout"><span class="k">Hits</span><span class="v" id="r-hits">0</span></div>
<div class="readout"><span class="k">Average score</span><span class="v" id="r-score">--</span></div>
</div></div>''',
"right-click-cps-test": '''<div class="instrument">
<div class="instrument-head"><span class="instrument-title">Right button speed</span><span class="live-dot">ready</span></div>
<div class="test-screen" id="right-box" role="button" tabindex="0" aria-label="Right click here"><span class="test-hint" id="right-hint">Right click once to begin a 5 second round. The menu is blocked inside this box.</span></div>
<div class="readouts">
<div class="readout"><span class="k">Speed</span><span class="v" id="right-cps">--</span></div>
<div class="readout"><span class="k">Clicks</span><span class="v" id="right-total">0</span></div>
<div class="readout"><span class="k">Time</span><span class="v" id="right-span">0.0<small> s</small></span></div>
</div></div>''',
"psa-method-calculator": '''<div class="instrument">
<div class="instrument-head"><span class="instrument-title">PSA steps</span><span class="live-dot">instant</span></div>
<div class="field-row">
<div class="field"><label for="psa-dpi">Mouse DPI</label><input id="psa-dpi" type="number" value="800" min="1"></div>
<div class="field"><label for="psa-sens">In game sensitivity</label><input id="psa-sens" type="number" value="1.5" min="0.01" step="0.01"></div>
</div>
<div id="psa-out"></div>
</div>''',
}

TOOL_GUIDE = {
"mouse-dpi-checker": (["A browser cannot read DPI from a mouse directly. The only honest way to find it is to move a known physical distance and count how many pixels the pointer covered.",
"Place the mouse at one edge of a bank card or a sheet of paper, press start, then move in a straight line to the other edge. Enter the length and the tool divides your pixel path by the distance in inches."],
[("How do I change my mouse DPI?", "Most mice have a DPI button that cycles through preset steps. To learn how to check mouse DPI, press it until the light or the readout matches the value you want. For exact figures, open the manufacturer software and set each step yourself, then confirm the measured result with this mouse DPI checker. Without software, the system pointer speed slider is the only fallback."),
("What does the DPI button on a mouse do?", "The DPI button switches the sensor to the next preset step, often shown by a small light or a blink pattern. It measures nothing on its own and simply picks between values the driver already stores. Press it once, then run a DPI test to see how far the cursor travels per inch, which turns a vague step change into a number you can compare."),
("What is the difference between DPI and sensitivity?", "DPI is a hardware setting. It is how many counts the sensor reports for each inch of movement. Sensitivity is a software multiplier applied to those counts inside the game. Set DPI first, then tune in game sensitivity to taste, and leave the Windows pointer speed at its default so the raw counts stay honest. A quick DPI check before and after keeps both values predictable, and a DPI tester confirms the sensor really changed.")]),
"mouse-polling-rate-checker": (["Polling rate is how many times per second a mouse reports its position to the computer. A higher number means more frequent updates, not better accuracy on its own.",
"This tool counts movement events over a fixed window. Browsers group some events together, so the reading is an estimate of what the page receives rather than a hardware benchmark."],
[("What rate should I aim for?", "125 Hz suits office work. Many gaming mice run at 500 Hz or 1000 Hz."),
("Why does the number move around?", "Event grouping and short movement make the sample noisy. Keep moving steadily for the full window."),
("Can I change the rate here?", "No. Polling rate is set in the mouse software or hardware.")]),
"mouse-wheel-tester": (["A scroll wheel that jumps or skips is hard to confirm by feel alone, because the fault only shows up for a split second. This scroll wheel test counts every step the browser receives and flags the classic signs of a worn encoder.",
"Scroll down slowly one notch at a time, then flick the wheel quickly, then repeat both passes upwards. A healthy wheel sends one event per notch in the direction you turned, with no sudden steps the other way and no ghost scrolling after you stop."],
[("What is a reverse scroll?", "A reverse scroll is an encoder fault. You turn the wheel one way and it sends a single notch the other way, so the page jumps back for a split second. People also call it scroll wheel jitter or a wrong way step. It is the most common problem a mouse wheel test or scroll wheel checker catches, and it usually gets worse as the encoder wears."),
("How do I know if my scroll wheel is broken?", "Scroll up and down, slowly and then fast, for twenty or more notches each way. A healthy wheel counts every step in the direction you turned with no reverse jumps, so the reverse jump counter stays at zero. If it climbs while you scroll steadily, the encoder is dirty or worn. This scroll test tells a real fault from a settings problem in under a minute."),
("Can a reverse scroll be fixed?", "Often, yes. Blow compressed air around both sides of the wheel while you spin it, then roll it quickly in both directions for a minute to clear dust from the encoder. If that does not help, a drop of isopropyl alcohol can clean the contacts. A badly worn encoder has to be replaced, so retest with the mouse wheel tester after each fix.")]),
"edpi-calculator": (["eDPI is your mouse DPI multiplied by your in game sensitivity. It describes the aim speed that actually matters and lets you compare setups across different mice.",
"Enter both numbers and the tool returns eDPI and the physical distance needed for a full turn. Copy those values when you change hardware to keep your aim unchanged."],
[("Does eDPI work across games?", "Only loosely. Games handle sensitivity differently, so treat eDPI as a guide within one title."),
("What is a typical eDPI?", "Many players sit between 400 and 3200, but comfort matters more than a target number."),
("Why include centimetres per turn?", "It describes the physical motion your arm makes and is easier to feel than a raw number.")]),
"mouse-latency-test": (["Click latency is the delay between a press and a visible response. A browser cannot measure the full hardware path, but it can estimate the time until a frame is produced.",
"Click repeatedly in the box. Each press records how long the next animation frame takes to arrive. Use the average as a rough indicator and compare under the same conditions."],
[("Is this a hardware benchmark?", "No. It includes browser and display timing and cannot isolate the mouse switch."),
("Why does the first click look slow?", "The page is still settling. Ignore the earliest samples."),
("How can I lower the reading?", "Use a wired connection, close other tabs and reduce background load.")]),
"double-click-test": (["A worn switch can register two clicks from one press. The gap between clicks is the clearest sign because no finger can produce an extremely short interval.",
"Click at a normal pace and watch the last gap. Gaps under 150 milliseconds are flagged and very short gaps point to switch bounce rather than deliberate input."],
[("What gap is too short?", "Anything under about 80 ms is almost certainly a switch fault."),
("Can software cause this?", "Rarely. A debounce setting that is too low can contribute."),
("What should I do next?", "Read our guide on fixing a mouse that double clicks for cleaning and replacement steps.")]),
"clicks-per-minute-test": (["Clicks per minute shows how many left button presses you could make in a full minute. It is useful for tracking your own progress rather than comparing with other people.",
"Left click once to start the round then keep going for the full five seconds. The tool counts your clicks, works out the rate per second and scales it to a minute so the number is easy to compare."],
[("Which button should I use?", "Only the left button is measured here. Our right click tool covers the other button."),
("Why is the number so much higher than clicks per second?", "It is the same speed shown over a full minute instead of one second. Divide the result by 60 to get clicks per second."),
("Is a high score better?", "Only for speed based tasks. Precision games reward control more than raw pace.")]),
"mouse-accuracy-test": (["Accuracy matters more than speed in most aiming situations. This test asks you to click a series of targets as close to the centre as you can.",
"Each click scores by distance from the target centre and a new target appears immediately. Watch the average score climb as you settle into a rhythm."],
[("What does the score mean?", "It is a distance based value out of 100, with higher being closer to the centre."),
("Does it measure reaction time?", "No. It focuses on pointer precision rather than speed of response."),
("How do I improve?", "Lower your sensitivity, use a steady grip and slow down before each click.")]),
"right-click-cps-test": (["Right click speed is rarely measured, yet it matters in games that rely on aiming down sights or secondary actions. This tool isolates the right button.",
"Right click once to begin. The browser menu is suppressed inside the box so every press stays in the test. The round lasts five seconds."],
[("Why is my right hand slower?", "The right button usually uses a different finger with less practice."),
("Does this block my normal menu?", "Only inside the test area. The rest of the page works normally."),
("Can I use a trackpad?", "Yes, though the result describes the trackpad rather than a mouse.")]),
"psa-method-calculator": (["The PSA method is a way to find a sensitivity that feels right by comparing a series of scaled steps. It is popular in tactical shooter communities.",
"Enter your current DPI and in game sensitivity. The tool builds a table of eDPI steps with the matching sensitivity and centimetres per turn so you can test each one."],
[("What does each step mean?", "Each row scales your current eDPI by a factor so you can feel a controlled range."),
("How long should I test each step?", "Spend a few minutes in the same practice scenario before choosing."),
("Is there a correct answer?", "No. The method finds what suits your grip and play style.")]),
}

# ---------------------------------------------------------------------------
# Long form copy blocks for individual tool pages.
# Keyed by slug: (h1 text, full guide section markup).
# The H1 must match the page <title> exactly, and the tool panel, styles and
# scripts are untouched: only the copy below the panel is replaced.
# ---------------------------------------------------------------------------
ACCURACY_COPY = f'''<section class="section"><div class="wrap"><div class="prose">
<h2>How the Mouse Accuracy Test Works</h2>
<p>The test shows one circular target at a time. Click the target and a new one appears at a different spot in the box, so the round keeps going as long as you keep hitting. Every press is judged on the spot in your browser, with no countdown to wait through and no server call.</p>
<p>The rule is simple. A press inside the target counts as a hit, and a press outside counts as a shot that missed. Nothing is grouped into fixed batches of thirty targets. You decide when the round ends by pressing Start over, which clears the shots, the hits and the average score back to zero.</p>
<ul>
<li>Click anywhere inside the target circle to score a hit.</li>
<li>Press outside the circle and the press still counts, which lowers your average.</li>
<li>Each new target lands in a random position, so you cannot predict the next click.</li>
<li>The readouts update after every single press, so you see the effect of a wild click at once.</li>
</ul>
<p>Because the target never disappears on a timer, this is a test of control rather than reaction speed. You can take as long as you like before each click, which is exactly what you want when you are training precision.</p>

<h2>Key Metrics Explained: Accuracy, Speed, and Center Precision</h2>
<p>The panel reports three numbers. They answer different questions, and reading them together tells you far more than any one of them alone.</p>
<ul>
<li><strong>Shots</strong> is the total number of presses you made inside the target box, whether they landed on the target or not.</li>
<li><strong>Hits</strong> is how many of those presses landed inside the circle. On its own it grows with persistence, so compare it against shots rather than treating it as a score.</li>
<li><strong>Average score</strong> is the headline figure. Each press earns a value from 100 for a click dead on the centre down to 0 at twice the target radius, and the panel shows the running mean across the whole round.</li>
</ul>
<p>The average score is where centre precision lives. A click just inside the edge is a hit and it raises your hit count, yet it scores far less than a click at the middle. Two rounds can show an identical hit ratio while the average score differs by twenty points, and the higher average is the more accurate hand. That is why the average matters more than raw hits when you are judging aim.</p>
<p>If you want a percentage instead, divide hits by shots. Sixteen hits from twenty presses is eighty percent, which reads easily against a benchmark such as a goal of eighty percent or better. Read the percentage and the average together. A high percentage with a low average means you are clipping edges. A low percentage with a high average means you are hitting well when you commit but rushing the rest.</p>
<p>This page does not measure the time taken per target, so treat speed as something you infer from your own rhythm rather than a figure the panel reports. Move the pointer across the box quickly, slow down for the final approach, and let the score tell you whether that pace is sustainable.</p>

<h2>What Affects Your Mouse Clicking Accuracy</h2>
<p>A missed click is rarely about effort. It usually traces back to the chain between your hand and the pixels on screen. Work through these four links in order, because the last one cannot fix a fault in the first.</p>
<ul>
<li><strong>Sensor tracking.</strong> The sensor reads the surface many times a second. Dust on the lens, a worn pad or a surface it reads poorly can make the cursor jitter or lose tracking during a fast move, which shows up here as a click that lands far from where you aimed. Clean the lens with a dry cloth and retest before changing anything else.</li>
<li><strong>Mouse pad surface.</strong> Cloth pads slow the mouse slightly and give you more stopping control. Hard pads glide faster but demand a steadier hand. A curled, damp or greasy pad creates uneven friction, so the same hand movement covers a different distance depending on where you start.</li>
<li><strong>DPI and sensitivity.</strong> Higher DPI moves the cursor further per inch of hand travel. That makes a fast flick cover more screen, but it also magnifies every small tremor, so overshoot becomes more likely. Many players settle between 400 and 1600 DPI for control work and adjust in game sensitivity around it. Use the <a href="/tool/mouse-dpi-checker/">DPI checker</a> to confirm what your mouse is actually set to.</li>
<li><strong>Polling rate.</strong> The report rate decides how often the mouse tells the computer where it is. At 125 Hz that happens every 8 milliseconds, at 1000 Hz every millisecond. A low rate on a fast flick means the cursor steps across the screen in visible jumps, and your click can land between two positions you thought you were aiming at. Run the <a href="/tool/mouse-polling-rate-checker/">polling rate test</a> to see what your mouse really delivers.</li>
</ul>
<p>One setting outside this list matters just as much. Windows calls it Enhance pointer precision, and it is mouse acceleration. With it on, a fast movement covers more distance than a slow movement over the same physical travel, so your hand never learns a fixed distance to a target. Turning it off gives you the same cursor displacement for the same hand movement every time, which is the foundation of everything below.</p>

<h2>How to Improve Your Cursor Control and Aim Consistency</h2>
<p>Precision improves through repetition at a controlled pace, not through long sessions at maximum speed. Short rounds repeated often build the link between a hand movement and a cursor distance far faster than one exhausting session.</p>
<p>Start slow on purpose. Click each target as accurately as you can with no concern for how quickly the round progresses. Let the average score climb to a steady figure over several rounds. Only when that number stops changing should you allow your hand to move faster, and if the average drops, ease back. This staged approach keeps you working on the skill that is actually weak.</p>
<p>Next, work on stopping rather than starting. Most misses come from the pointer travelling past the target, not from failing to move. Practise bringing the cursor to the centre and letting it settle for a moment before you press. Aim with the arm and wrist for the large move across the box, then use the fingers for the small final correction. This division of labour is what makes a click feel deliberate instead of lucky.</p>
<p>Then add consistency checks. Run a few rounds with the same settings and note the average score. Change one thing at a time, such as a lower DPI step or a fresh pad surface, and run the same number of rounds again. Keep the change only if the average holds or improves. Changing several variables at once tells you nothing about which one helped.</p>
<p>Finally, keep sessions short and regular. A few focused rounds each day beat a single long session, because the point is to repeat a clean movement until it becomes automatic. If you feel your hand tensing, stop, relax your grip and reset. Tension is the most common cause of a sudden drop in the average score.</p>

<div class="faq" style="margin-top:2rem">
<h2>Frequently Asked Questions</h2>
<details class="faq-item"><summary>What is considered a good accuracy score on a mouse accuracy test?</summary><div class="a">A hit ratio of about eighty percent or better is a solid result, and anything above ninety percent is strong. On this page also watch the average score, since a click near the edge counts as a hit but scores low. A high hit ratio paired with an average above eighty means you are landing near the centre rather than scraping the rim.</div></details>
<details class="faq-item"><summary>How long should I practice with a mouse accuracy test each day?</summary><div class="a">Ten to fifteen minutes is plenty. Split it into a few short rounds with a pause between them rather than one long grind. Short bursts repeated daily build control faster, and they let you notice fatigue before it quietly drags your score down.</div></details>
<details class="faq-item"><summary>Why do I miss more targets when I try to click faster?</summary><div class="a">Speed shortens the time your hand has to correct its path, so the pointer arrives early and overshoots. Rushing also makes you press before the cursor has settled, which turns a near miss into a click outside the circle. Slow down until the average score is stable, then raise the pace in small steps and stop as soon as the average drops.</div></details>
<details class="faq-item"><summary>Does turning off mouse acceleration improve accuracy test performance?</summary><div class="a">It usually does, because acceleration makes the same hand movement cover different distances at different speeds. With it off the cursor moves in direct proportion to your hand, so the distance to a target becomes predictable and repeatable. In Windows, open Settings, go to Bluetooth and devices, then Mouse, and switch off Enhance pointer precision. On macOS, open System Settings, then Mouse, then Advanced, and turn off pointer acceleration.</div></details>
</div>
</div></section>'''

DPI_GUIDE_SECTION = '''<section class="section"><div class="wrap"><div class="prose prose-wide">
<h2>How to read your DPI result</h2>
<p>Your measured horizontal DPI is the number to compare. The four bands below describe what each range feels like in use and where it fits, from an office sensor up to an interpolated 3200 setting. Find the band your result falls into first. The vertical value and the deviation from your rated DPI then cover what a band alone cannot, namely whether the sensor scales both axes evenly and whether it matches the setting you chose.</p>
<table>
<thead><tr><th>DPI range</th><th>What it means</th><th>Best for</th></tr></thead>
<tbody>
<tr><td><strong>Below 400</strong></td><td>An office sensor or the lowest step. The cursor moves a short distance per inch, so it feels steady but slow.</td><td>Typing and browsing</td></tr>
<tr><td><strong>400 to 800</strong></td><td>Controlled, predictable movement that a mouse DPI test reproduces easily.</td><td>Everyday work and casual gaming</td></tr>
<tr><td><strong>800 to 1600</strong></td><td>The most common gaming band. Responsive without jitter, where most DPI test results for shooters land.</td><td>Competitive play</td></tr>
<tr><td><strong>Above 1600</strong></td><td>Steps like 3200 are mostly marketing. The sensor interpolates counts, which can add jitter.</td><td>Rarely needed. Check the deviation</td></tr>
</tbody>
</table>
<p>The table gives you a range, not a verdict. A DPI analyzer that reports both axes is worth more than one that hides a discrepancy behind an average, and the gap between the real figure and the one printed in your driver is the number to watch.</p>

<h2>What is mouse DPI, and what do the numbers mean?</h2>
<div class="split-media">
<div class="split-media-text">
<p><strong>DPI</strong> means dots per inch, also called CPI, counts per inch. It sets how far the cursor moves for each inch of hand travel, so treat it as a sensitivity setting, not a quality grade. A mouse DPI tester cannot read the sensor directly, which is why every figure here comes from a measured distance rather than a request to the hardware.</p>
<p>The figure in your driver is only a claim. Move a known distance, such as a bank card, and the tool divides your pixel path by that length to show the real value.</p>
<p>That measured number is what you carry into aim training and in game settings. Two mice can both show 800 in their software and still track differently, so a quick mouse DPI test before you compare them keeps the rest of your tuning honest.</p>
</div>
<figure class="split-media-fig">
<img src="/assets/img/dpi-explainer.jpg" alt="Semi-realistic render of a light grey wireless gaming mouse with an orange accent, framed by a DPI slider, a tick scale and a protractor gauge" width="1340" height="945" loading="lazy">
</figure>
</div>

<h2>Result looks wrong? Check these six things</h2>
<p>A reading that looks off is almost always a problem with method rather than a faulty sensor. Match your symptom below and check the cause it points to before you decide the hardware is at fault. Fix one thing at a time and run a second pass, because a single change is the only way to tell whether a fix actually helped. Treat the reference length as the part that matters most, since it sets how much a small slip can skew the result.</p>
<ul class="tips-grid">
<li><strong>Reading higher than your driver setting.</strong> Check the surface. A soft pad that bunches lifts the sensor mid stroke, and the tool counts that extra travel as distance.</li>
<li><strong>Reading changes between runs.</strong> Check the stroke. Pauses and direction changes add pixel path without adding physical movement, which inflates the figure.</li>
<li><strong>Reading off by a wide margin.</strong> Check where the run started and ended. Overhanging either edge changes the reference length more than any sensor error does.</li>
<li><strong>One run clean and the next noisy.</strong> Repeat the run three times and read the middle value. A single pass is too noisy to compare against a driver setting, so treat any one off figure with suspicion.</li>
<li><strong>Reading very high above 1600 DPI.</strong> Switch from a bank card to an A4 sheet. The longer reference spreads the same error over more distance.</li>
<li><strong>Reading never matches the driver.</strong> Check Windows pointer speed. Any value other than the 6th notch rescales raw counts before the browser sees them, so the test reports the scaled figure.</li>
</ul>
<div class="quick-ref">
<span class="quick-ref-title">Quick reference</span>
<dl>
<div><dt>Bank card</dt><dd>85.6 mm wide, fixed by standard</dd></div>
<div><dt>A4 sheet</dt><dd>297 mm long, better above 1600 DPI</dd></div>
<div><dt>Common steps</dt><dd>400, 800, 1600, 3200</dd></div>
<div><dt>Windows default</dt><dd>6th notch, no acceleration</dd></div>
</dl>
</div>

<div class="faq" style="margin-top:2rem"><h2>Common questions</h2><details class="faq-item"><summary>How do I change my mouse DPI?</summary><div class="a">Most mice have a DPI button that cycles through preset steps. To learn how to check mouse DPI, press it until the light or the readout matches the value you want. For exact figures, open the manufacturer software and set each step yourself, then confirm the measured result with this mouse DPI checker. Without software, the system pointer speed slider is the only fallback.</div></details><details class="faq-item"><summary>What does the DPI button on a mouse do?</summary><div class="a">The DPI button switches the sensor to the next preset step, often shown by a small light or a blink pattern. It measures nothing on its own and simply picks between values the driver already stores. Press it once, then run a DPI test to see how far the cursor travels per inch, which turns a vague step change into a number you can compare.</div></details><details class="faq-item"><summary>What is the difference between DPI and sensitivity?</summary><div class="a">DPI is a hardware setting. It is how many counts the sensor reports for each inch of movement. Sensitivity is a software multiplier applied to those counts inside the game. Set DPI first, then tune in game sensitivity to taste, and leave the Windows pointer speed at its default so the raw counts stay honest. A quick DPI check before and after keeps both values predictable, and a DPI tester confirms the sensor really changed.</div></details></div>
</div></section>'''

WHEEL_GUIDE_SECTION = '''<section class="section"><div class="wrap"><div class="prose prose-wide">
<h2>How to read your scroll wheel result</h2>
<p>Your total scroll steps are the headline figure, but the reverse jump count is what separates a healthy wheel from a worn encoder. Scroll both directions first, then match your reverse jump count to the three bands below. A clean pass shows zero jumps. One or two during slow, steady scrolling usually points to dust inside the wheel. Three or more means the encoder is reading pulses out of order, which is the classic hardware fault behind a page that scrolls up when you turn the wheel down.</p>
<table>
<thead><tr><th>Reverse jumps</th><th>What it means</th><th>What to do next</th></tr></thead>
<tbody>
<tr><td><strong>Zero</strong></td><td>Every step landed in the direction you turned. The wheel and its encoder are working as they should.</td><td>Nothing. Your wheel passed the scroll test.</td></tr>
<tr><td><strong>One or two</strong></td><td>Dust or a weak wireless signal is causing the odd wrong step, or a touchpad lifted mid swipe.</td><td>Blow compressed air around the wheel and retest.</td></tr>
<tr><td><strong>Three or more</strong></td><td>The encoder is reading pulses out of order. The wheel scrolls the wrong way for a split second.</td><td>Clean the encoder or replace the wheel.</td></tr>
</tbody>
</table>
<p>The table gives you a verdict, not a repair. A mouse wheel test that counts reverse jumps beats a simple scroll tester that only adds up steps, because a wheel can send the right number of events and still scroll the wrong way. Watch the counter while you turn the wheel slowly, then check whether any step landed against your direction.</p>

<h2>What is a scroll wheel test, and what do the numbers mean?</h2>
<div class="split-media">
<div class="split-media-text">
<p><strong>A scroll wheel test</strong> is a browser tool that counts every step your mouse wheel sends while you turn it. Unlike a normal scroll test that only measures speed, this mouse scroll test watches the direction of each step so it can spot the faults that a plain counter misses.</p>
<p>Each notch of the wheel sends a scroll event to the browser. The tool adds those events to the up or down counter and flags any single step that goes the wrong way in the middle of a steady scroll. That wrong way step is a reverse jump, and it is the clearest sign of a worn encoder.</p>
<p>The max delta value is the largest distance the browser reported for one step. It varies by browser and operating system, so do not compare it with another machine. What matters is that your own steps stay consistent from notch to notch.</p>
</div>
<figure class="split-media-fig">
<img src="/assets/img/wheel-1.svg" alt="Diagram showing a mouse scroll wheel with up and down arrows, explaining how each notch sends one scroll event during a scroll wheel test" width="800" height="450" loading="lazy">
</figure>
</div>

<h2>Wheel jumps or skips? Check these six things</h2>
<p>A jumpy wheel is rarely a fault you have to live with. Match your symptom below and check the cause it points to before you decide the hardware is broken. Fix one thing at a time and run the mouse wheel tester again after each change, because that is the only way to know which fix worked.</p>
<ul class="tips-grid">
<li><strong>Page scrolls up when you turn the wheel down.</strong> Check the encoder. A dirty or worn encoder reads the pulses out of order, so the mouse sends a step the wrong way for a split second.</li>
<li><strong>Some notches register nothing.</strong> Check for dust and a weak signal. Debris blocks the wheel, and a low battery on a wireless mouse drops events.</li>
<li><strong>The wheel keeps scrolling after you stop.</strong> Check free spin mode. Some mice have a button behind the wheel that switches to a spinning mode, and that is normal rather than a fault.</li>
<li><strong>Steps feel uneven or floaty.</strong> Check smooth scrolling. The browser or the mouse software can smooth the steps, which feels like lag and hides the true delta.</li>
<li><strong>The wheel works in one app but not another.</strong> Check the software. A remapped wheel or two mouse utilities running at once can conflict, so close the extras and retest.</li>
<li><strong>Reverse jumps never go away after cleaning.</strong> Check the warranty. A worn encoder is a hardware fault, and many brands replace the mouse for it.</li>
</ul>
<div class="quick-ref">
<span class="quick-ref-title">Quick reference</span>
<dl>
<div><dt>Reverse jump</dt><dd>One wrong way step during a steady scroll</dd></div>
<div><dt>Healthy wheel</dt><dd>One event per notch, all one direction</dd></div>
<div><dt>Max delta</dt><dd>Largest reported step, varies by system</dd></div>
<div><dt>Free spin</dt><dd>Wheel keeps turning after you stop</dd></div>
</dl>
</div>

<figure class="article-fig"><img src="/assets/img/wheel-2.svg" alt="Two line charts comparing a healthy scroll wheel that steps evenly in one direction against a faulty wheel with a reverse jump spike" width="800" height="450" loading="lazy"><figcaption>A healthy wheel draws clean steps in one direction. A reverse jump spike points to a worn encoder.</figcaption></figure>

<div class="faq" style="margin-top:2rem"><h2>Common questions</h2><details class="faq-item"><summary>What is a reverse scroll?</summary><div class="a">A reverse scroll is an encoder fault. You turn the wheel one way and it sends a single notch the other way, so the page jumps back for a split second. People also call it scroll wheel jitter or a wrong way step. It is the most common problem a mouse wheel test or scroll wheel checker catches, and it usually gets worse as the encoder wears.</div></details><details class="faq-item"><summary>How do I know if my scroll wheel is broken?</summary><div class="a">Scroll up and down, slowly and then fast, for twenty or more notches each way. A healthy wheel counts every step in the direction you turned with no reverse jumps, so the reverse jump counter stays at zero. If it climbs while you scroll steadily, the encoder is dirty or worn. This scroll test tells a real fault from a settings problem in under a minute.</div></details><details class="faq-item"><summary>Can a reverse scroll be fixed?</summary><div class="a">Often, yes. Blow compressed air around both sides of the wheel while you spin it, then roll it quickly in both directions for a minute to clear dust from the encoder. If that does not help, a drop of isopropyl alcohol can clean the contacts. A badly worn encoder has to be replaced, so retest with the mouse wheel tester after each fix.</div></details></div>
</div></section>'''

LATENCY_GUIDE_SECTION = '''<section class="section"><div class="wrap"><div class="prose prose-wide">
<h2>How to read your latency result</h2>
<p>Your average figure is the number to compare, and it measures one slice of the whole path. This mouse latency test times the wait between your press and the next frame the browser paints, so it captures input handling and rendering rather than the switch itself. The bands below describe what each range feels like in practice. Read your average first, then check the spread, because a low average with a wide spread is a less stable setup than a slightly higher average that never moves.</p>
<table>
<thead><tr><th>Average delay</th><th>What it means</th><th>Best for</th></tr></thead>
<tbody>
<tr><td><strong>Under 16 ms</strong></td><td>Inside one frame at 60 Hz. The delay is small enough that your hand and the cursor feel connected.</td><td>Competitive play and fast aiming</td></tr>
<tr><td><strong>16 to 33 ms</strong></td><td>One to two frames of delay. Normal for a healthy desktop and unnoticeable in everyday work.</td><td>Everyday use and casual gaming</td></tr>
<tr><td><strong>33 to 50 ms</strong></td><td>Two to three frames. Fast flicks start to feel slightly behind your hand.</td><td>Workable, but worth tuning</td></tr>
<tr><td><strong>Above 50 ms</strong></td><td>More than three frames. Either the machine is busy or something in the chain is slow.</td><td>Investigate before you blame the mouse</td></tr>
</tbody>
</table>
<p>A latency testing tool like this one gives you a range, not a lab grade. A click delay test in a browser inherits the timing of the page around it, so treat the figure as a relative signal that you compare against your own setup on another day.</p>

<h2>What is mouse input lag, and where does it come from?</h2>
<p><strong>Mouse input lag</strong> is the total delay between moving or pressing your physical mouse and seeing that action on screen. The end to end figure is never one number, because three separate stages each add their own wait.</p>
<figure class="wide-fig">
<img src="/assets/img/latency-explainer.svg" alt="Diagram of a mouse, a processor and a monitor stacked vertically and linked by arrows, showing the three stages of mouse input lag from hardware through the system to the display" width="920" height="1100" loading="lazy">
</figure>
<p><strong>Hardware and sensor.</strong> The optical sensor has to capture surface movement, the onboard controller has to turn that into coordinates, and the packet has to travel over the cable or the wireless link. A wireless mouse adds a little here, which is why a wired connection usually measures tighter.</p>
<p><strong>Operating system.</strong> The system receives the USB interrupt, the driver turns the raw packet into a pointer move, and the change is handed to the active window. A busy processor stretches this stage, and so does any software that intercepts input.</p>
<p><strong>Render and display.</strong> The compositor draws the new frame, the graphics pipeline finishes it, and the panel shows it at the next refresh. This last stage is often the largest, and it is why a high refresh monitor feels more immediate even when nothing else changed.</p>
<p>A well tuned gaming setup can keep the full motion path under a few milliseconds. An office machine on a Bluetooth connection can sit above fifteen, and both are working as intended. What matters is that you know which band yours belongs to before you change hardware.</p>

<h2>Delay looks high? Check these six things</h2>
<p>A slow reading is usually the machine rather than the mouse. Match your symptom below and check the cause it points to before you replace anything. Change one thing at a time and run the mouse delay test again, because a single change is the only way to tell whether a fix helped.</p>
<ul class="tips-grid">
<li><strong>Average climbs while other work runs.</strong> Check the load. A busy processor delays the frame after your press, so close extra tabs and pause downloads before you retest.</li>
<li><strong>Reading is far worse than a friend's machine.</strong> Check the refresh rate. A 60 Hz panel caps how quickly any frame can appear, so the same mouse measures looser on it.</li>
<li><strong>Wireless mouse reads higher than a wired one.</strong> Check the link and the battery. A weak signal or a low cell adds retries, and moving the receiver closer often closes the gap.</li>
<li><strong>Spread is wide with an okay average.</strong> Check for smoothing and input software. A mouse delay tester that jumps between runs points to something interfering rather than a constant cost.</li>
<li><strong>Delay appeared after a driver update.</strong> Check the version. Roll back the mouse or graphics driver and repeat the run to confirm the update caused it.</li>
<li><strong>The reading never settles at all.</strong> Check the browser. Extension overlays and hardware acceleration settings change frame timing, so try a clean window before you trust the figure.</li>
</ul>
<div class="quick-ref">
<span class="quick-ref-title">Quick reference</span>
<dl>
<div><dt>One frame at 60 Hz</dt><dd>About 16.7 ms, the usual floor</dd></div>
<div><dt>One frame at 144 Hz</dt><dd>About 6.9 ms, a tighter ceiling</dd></div>
<div><dt>Typical desktop</dt><dd>16 to 33 ms end to end</dd></div>
<div><dt>Sample to ignore</dt><dd>The first two presses after load</dd></div>
</dl>
</div>

<div class="faq" style="margin-top:2rem"><h2>Common questions</h2><details class="faq-item"><summary>Can a browser measure real click latency?</summary><div class="a">Not the full hardware path. This mouse click latency test times the gap between your press and the next painted frame, so it covers input handling and rendering but cannot isolate the switch. That makes it useful as a mouse response time test for comparing your own setup between changes, rather than a spec sheet figure you quote against a review site.</div></details><details class="faq-item"><summary>What counts as a good result?</summary><div class="a">Under one frame of your display is the practical target, which is about 16 ms at 60 Hz and about 7 ms at 144 Hz. Anything in the 16 to 33 ms band is normal for a desktop. Treat this latency testing figure as a baseline you improve against, not a pass or fail mark, since the browser adds its own overhead on top of the mouse.</div></details><details class="faq-item"><summary>Why does my result change between runs?</summary><div class="a">Frame timing is shared with everything else the page is doing, so background tabs, a full screen video or a busy processor all shift the number. Press ten times at a steady rhythm and compare the average rather than a single press. If a mouse delay tester keeps swinging by more than ten milliseconds, look for interference before you look at the mouse.</div></details></div>
</div></section>'''

TOOL_COPY_BLOCKS = {
    "mouse-accuracy-test": ("Mouse Accuracy Test \u2013 Online Click Precision & Aim Training", ACCURACY_COPY),
    "mouse-dpi-checker": ("DPI Checker", DPI_GUIDE_SECTION),
    "mouse-wheel-tester": ("Scroll Wheel Test", WHEEL_GUIDE_SECTION),
    "mouse-latency-test": ("Latency Test", LATENCY_GUIDE_SECTION),
}

def faqs_from_section(guide_section):
    """Read the FAQ back out of a rendered copy block.

    A page with its own copy block publishes the questions it actually shows,
    so the FAQPage markup has to be built from that same HTML rather than from
    the TOOL_GUIDE list. Keeping one source means a rewritten question can
    never leave the structured data quoting a question the page no longer
    asks.
    """
    pairs = []
    for question, answer in re.findall(
            r'<details class="faq-item"><summary>(.*?)</summary>'
            r'<div class="a">(.*?)</div></details>', guide_section, flags=re.S):
        plain_q = html.unescape(re.sub(r"<[^>]+>", "", question)).strip()
        plain_a = html.unescape(re.sub(r"<[^>]+>", "", answer)).strip()
        if plain_q and plain_a:
            pairs.append((plain_q, plain_a))
    return pairs

def related_tools_html(owner_slug):
    meta = {s: (n, d, g) for s, n, d, g in TOOLS}
    cards = []
    for slug in RELATED_TOOLS[owner_slug]:
        n, d, g = meta[slug]
        cards.append(f'''<a class="rt-card" href="/tool/{slug}/">
<span class="rt-icon" aria-hidden="true">{html.escape(g)}</span>
<h3 class="rt-title">{html.escape(n)}</h3>
<p class="rt-desc">{html.escape(d)}</p>
<span class="rt-more">Open tool <span aria-hidden="true">&rarr;</span></span>
</a>''')
    # Fourth card: a guide to the full tool library, per the reference template.
    cards.append('''<a class="rt-card" href="/tool/">
<span class="rt-icon rt-icon-arrow" aria-hidden="true"><svg viewBox="0 0 48 48"><path d="M15 24h18m-7-7 7 7-7 7" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" fill="none"/></svg></span>
<h3 class="rt-title">See more tools</h3>
<p class="rt-desc">Browse every free mouse test and calculator on one page.</p>
<span class="rt-more">See all tools <span aria-hidden="true">&rarr;</span></span>
</a>''')
    return ('<section class="section rt-section"><div class="wrap">'
            '<div class="section-head"><span class="kicker">Keep exploring</span>'
            '<h2>Explore more tools</h2>'
            '<p>Three more tests that fit naturally with this one.</p></div>'
            '<div class="rt-grid rt-theme">' + "".join(cards) + '</div>'
            '</div></section>')

def build_tool_page(slug):
    name, desc, glyph = {s: (n, d, g) for s, n, d, g in TOOLS}[slug]
    seo_title, seo_desc = SEO_META[slug]
    how, faqs = TOOL_GUIDE[slug]
    # Normalise question casing once so the fold label and the FAQPage markup
    # always publish the same string.
    faqs = [(title_case(q), a) for q, a in faqs]
    how_html = "".join("<p>" + html.escape(p) + "</p>" for p in how)
    faq_html = "".join(
        "<details class=\"faq-item\"><summary>" + html.escape(q) + "</summary><div class=\"a\">" + html.escape(a) + "</div></details>"
        for q, a in faqs)
    # Pages that supply their own copy block keep the H1 identical to the <title>.
    if slug in TOOL_COPY_BLOCKS:
        h1, guide_section = TOOL_COPY_BLOCKS[slug]
        # The block owns its own FAQ, so publish exactly what it shows.
        faqs = [(title_case(q), a) for q, a in faqs_from_section(guide_section)]
    else:
        h1, guide_section = name, f'''<section class="section"><div class="wrap"><div class="prose">
<span class="kicker">How it works</span><h2>What the numbers mean</h2>
{how_html}
<div class="faq" style="margin-top:2rem"><h2>Common questions</h2>{faq_html}</div>
</div></section>'''
    crumbs = [("Home", "/"), ("Tools", "/tool/"), (name, None)]
    body = f'''<main>
<div class="page-head wrap" style="padding-top:clamp(.5rem,2vw,1.1rem);padding-bottom:.9rem"><h1>{html.escape(h1)}</h1>
<p class="sub">{html.escape(desc)}</p></div>
<section class="section section-tool" style="border-top:0;padding-top:.75rem"><div class="wrap">
{TOOL_PANELS[slug]}
<div class="note tool-privacy"><strong>Privacy.</strong> This tool runs entirely in your browser. Nothing you click or move is uploaded or stored.</div>
</div></section>
{guide_section}
{related_tools_html(slug)}
</main>'''
    ld_blocks = (ld(breadcrumb_ld([("Home", "/"), ("Tools", "/tool/"), (name, "/tool/" + slug + "/")]))
                 + ld(web_page_ld(name, desc, "/tool/" + slug + "/"))
                 + ld({"@context": "https://schema.org", "@type": "SoftwareApplication",
                       "name": name, "applicationCategory": "UtilitiesApplication",
                       "operatingSystem": "Web browser", "url": DOMAIN + "/tool/" + slug + "/",
                       "description": desc})
                 + ld({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                       {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                       for q, a in faqs]}))
    return page(seo_title, seo_desc, "/tool/" + slug + "/", "tool", crumbs, body,
                extra_head=ld_blocks, body_attr=' data-tool="' + TOOL_KIND[slug] + '"',
                body_scripts='<script src="/assets/js/tools.js?v=' + asset_stamp("/assets/js/tools.js") + '"></script>')

# ---------------------------------------------------------------------------
# Article detail pages
# ---------------------------------------------------------------------------
ARTICLE_BODIES = {
"best-wireless-gaming-mouse": [
("Why wireless changed", ["Wireless gaming mice are no longer a compromise on response. Modern implementations report at high rates and keep a stable connection, which makes them suitable for competitive play.", "The real differences now sit in weight, sensor consistency, switch feel and battery life. A light mouse reduces fatigue over long sessions while a larger shell suits a palm grip."]),
("What to look for", ["Start with shape and weight because you feel those every second. Sensor quality matters for tracking accuracy, and clean button presses matter more than a peak DPI figure.", "Check the polling rate and the software controls. Good software makes it easy to set DPI steps, bind buttons and update firmware."]),
("How to choose", ["Measure your hand length and grip style before you buy. A mouse that fits lets you aim with your wrist and fingers without constant correction.", "Use our DPI checker and polling rate tool on your current mouse first. Knowing what you have makes the upgrade decision much clearer."]),
],
"why-is-my-mouse-lagging": [
("Pointer lag versus stutter", ["Lag is a delay between moving the mouse and seeing the pointer respond. Stutter is uneven movement that freezes and jumps. They have different causes and need different fixes.", "A wireless connection issue usually shows as stutter. A system load problem shows as delay that grows when other programs are busy."]),
("Checks that solve most cases", ["Replace or charge the batteries, move the receiver closer and remove nearby USB devices that cause interference. Try a different USB port to rule out a faulty controller.", "Turn off pointer acceleration in your operating system and check that mouse software is not applying smoothing or a low polling rate."]),
("When to look deeper", ["If the problem appears only in one game, check frame rate and in game sensitivity settings. If it follows the mouse across every program, test with a different device to isolate the hardware."]),
],
"what-is-polling-rate-on-a-mouse": [
("The basic idea", ["Polling rate is the number of times each second that a mouse sends its position to the computer. A 125 Hz mouse reports every 8 milliseconds while a 1000 Hz mouse reports every millisecond.", "A higher rate reduces the gap between position updates. It does not make the sensor more accurate and it does not by itself make you aim better."]),
("What changes in practice", ["Pointer movement looks smoother at higher rates and click timing is recorded with finer resolution. The benefit is most noticeable when the pointer moves quickly across the screen.", "Higher rates use more processing power and battery. On older machines that cost can outweigh the gain."]),
("How to measure it", ["Use our polling rate tool and keep the mouse moving for the whole sample. Browsers group some events, so treat the number as an estimate of what the page receives."]),
],
"how-to-fix-mouse-double-clicking": [
("Why it happens", ["A double click from one press is usually switch bounce. The contacts inside the microswitch make and break contact for a few milliseconds before settling, and a worn switch makes that worse.", "Dirt or moisture can accelerate the wear. The fault tends to appear on the most used button first."]),
("Steps to try", ["Clean around the button edge with a dry cotton swab and press the button several times to work debris loose. Avoid liquids near the switch.", "If cleaning fails, the switch usually needs replacement. Many gaming mice use standard microswitches that can be soldered in by a repair shop."]),
("Confirm the fix", ["Run our double click test and look at the gap between presses. A healthy switch produces gaps that match your deliberate rhythm with no extremely short intervals."]),
],
}

# Article figures: three local SVGs per guide, shown one per section.
ARTICLE_FIGURES = {
    "best-wireless-gaming-mouse": [
        ("mouse-wireless-1.svg", "A dedicated link reports input at a high rate.", "Wireless mouse with signal waves"),
        ("mouse-wireless-2.svg", "Lighter mice reduce fatigue in long sessions.", "Mouse weight comparison bars"),
        ("mouse-wireless-3.svg", "A clean sensor path shows consistent tracking.", "Sensor path with sample points"),
    ],
    "why-is-my-mouse-lagging": [
        ("mouse-lag-1.svg", "Lag adds delay while stutter breaks up movement.", "Lag and stutter waveform comparison"),
        ("mouse-lag-2.svg", "Simple checks resolve most pointer problems.", "Four step troubleshooting checklist"),
        ("mouse-lag-3.svg", "A short receiver distance keeps the link clean.", "Receiver and wireless interference diagram"),
    ],
    "what-is-polling-rate-on-a-mouse": [
        ("poll-1.svg", "At 125 Hz a report arrives every eight milliseconds.", "Timeline of reports at 125 Hz"),
        ("poll-2.svg", "At 1000 Hz reports arrive far more often.", "Timeline of reports at 1000 Hz"),
        ("poll-3.svg", "A higher report rate looks smoother on screen.", "Smoothness comparison of two report rates"),
    ],
    "how-to-fix-mouse-double-clicking": [
        ("double-1.svg", "A worn switch can register two clicks from one press.", "Microswitch bounce illustration"),
        ("double-2.svg", "Very short gaps point to switch bounce.", "Click gap chart for healthy and faulty switches"),
        ("double-3.svg", "Clean the switch first, then replace it if needed.", "Three step switch repair steps"),
    ],
}

def build_article(slug):
    post = {p["slug"]: p for p in BLOG_POSTS}[slug]
    sections = ARTICLE_BODIES[slug]
    figs = ARTICLE_FIGURES[slug]
    toc = "".join("<li><a href=\"#s" + str(i) + "\">" + html.escape(h) + "</a></li>"
                  for i, (h, _) in enumerate(sections, 1))
    parts = []
    for i, (heading, paras) in enumerate(sections, 1):
        src, cap, alt = figs[i - 1] if i - 1 < len(figs) else (None, None, None)
        fig_html = ""
        if src:
            fig_html = (f'<figure class="article-fig"><img src="/assets/img/{src}" '
                        f'alt="{html.escape(alt)}" loading="lazy" width="800" height="450">'
                        f'<figcaption>{html.escape(cap)}</figcaption></figure>')
        parts.append(f'<section id="s{i}"><h2>{html.escape(heading)}</h2>'
                     + "".join("<p>" + html.escape(p) + "</p>" for p in paras)
                     + fig_html + "</section>")
    crumbs = [("Home", "/"), ("Blog", "/blog/"), (post["title"], None)]
    body = f'''<main>
<div class="page-head wrap"><span class="kicker">{html.escape(post["cat"])}</span>
<h1>{html.escape(post["title"])}</h1>
<div class="post-meta"><span>{post["date"]}</span><span class="sep">/</span><span>By the MouseClickTest team</span></div>
<p class="sub" style="margin-top:1rem">{html.escape(post["excerpt"])}</p></div>
<article class="section" style="border-top:0;padding-top:1.5rem"><div class="wrap"><div class="prose">
<div class="toc"><strong>In this guide</strong><ol>{toc}</ol></div>
{"".join(parts)}
<div class="note"><strong>Measure your own setup.</strong> Our browser tools can check DPI, polling rate and click behaviour in seconds. <a href="/tool/">Open the tool library</a>.</div>
</div></div></article>
<section class="cta-band"><div class="wrap inner"><div class="cta-copy"><div class="cta-title">Keep reading</div><p>More guides on mouse setup and buying.</p></div>
<a class="btn btn-primary" href="/blog/">Visit the blog</a></div></section>
</main>'''
    url = "/blog/" + slug + "/"
    ld_blocks = (ld(breadcrumb_ld([("Home", "/"), ("Blog", "/blog/"), (post["title"], url)]))
                 + ld({"@context": "https://schema.org", "@type": "Article",
                       "headline": post["title"], "description": post["excerpt"],
                       "datePublished": post["date"], "dateModified": post["date"],
                       "author": {"@type": "Organization", "name": "MouseClickTest"},
                       "publisher": {"@type": "Organization", "name": "MouseClickTest"},
                       "mainEntityOfPage": DOMAIN + url}))
    return page(post["title"], post["excerpt"], url, "blog", crumbs, body, extra_head=ld_blocks)

def build_faq():
    title = "Frequently Asked Questions | MouseClickTest"
    desc = "Answers to common questions about mouse DPI, polling rate, click tests and how to use the tools on MouseClickTest."
    items = [
        ("Are the tools free to use?", "Yes. Every tool on this site is free and runs in your browser without an account."),
        ("Do the tools upload my data?", "No. Clicks, movement and results stay on your device. Nothing is stored on a server."),
        ("How do I find my mouse DPI?", "Use our DPI checker with a bank card or a sheet of paper as a reference. A browser cannot read DPI directly, so it has to be measured."),
        ("What is a good polling rate?", "125 Hz is fine for daily use. Gaming mice often run at 500 Hz or 1000 Hz, which gives more frequent position updates."),
        ("Why does my mouse double click?", "A worn microswitch is the usual cause. Our double click test shows the gap between presses and our guide explains the fixes."),
        ("Can I use these tools on a trackpad?", "Yes for most click and timing tests, though the result describes the trackpad rather than a mouse."),
        ("Which tool should I start with?", "Start with the click speed test on the home page, then try polling rate and DPI for a fuller picture of your setup."),
        ("How do I contact you?", "Email contact@mouseclicktest.net with feedback, a correction or a bug report."),
    ]
    items = [(title_case(q), a) for q, a in items]
    faq_html = "".join("<details class=\"faq-item\"><summary>" + html.escape(q) + "</summary><div class=\"a\">" + html.escape(a) + "</div></details>" for q, a in items)
    crumbs = [("Home", "/"), ("FAQ", None)]
    body = f'''<main>
<div class="page-head wrap"><span class="kicker">Help</span><h1>Frequently asked questions</h1>
<p class="sub">Quick answers about the tools, your results and how this site works.</p></div>
<section class="section" style="border-top:0;padding-top:1.5rem"><div class="wrap"><div class="prose">
{faq_html}
<div class="note"><strong>Still need help?</strong> Write to <a href="mailto:{EMAIL}">{EMAIL}</a>.</div>
</div></div></section></main>'''
    ld_blocks = (ld(breadcrumb_ld([("Home", "/"), ("FAQ", "/faq/")]))
                 + ld({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                       {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                       for q, a in items]}))
    return page(title, desc, "/faq/", "more", crumbs, body, extra_head=ld_blocks)

# ---------------------------------------------------------------------------
# Copy check: no semicolons and no hyphens in visible prose.
# We scan the generated body text of content pages, ignoring markup and URLs.
# ---------------------------------------------------------------------------
def check_copy(files):
    import re
    problems = []
    for name, content in files.items():
        # strip script/style blocks and all tags
        text = re.sub(r"<script.*?</script>", " ", content, flags=re.S)
        text = re.sub(r"<style.*?</style>", " ", text, flags=re.S)
        text = re.sub(r"<[^>]+>", " ", text)
        text = html.unescape(text)
        # strip URLs, email addresses, ISO dates and numeric readout placeholders
        text = re.sub(r"https?://\S+", " ", text)
        text = re.sub(r"\S+@\S+", " ", text)
        text = re.sub(r"\d{4}-\d{2}-\d{2}", " ", text)   # ISO dates
        text = re.sub(r"--", " ", text)                    # readout placeholder
        if ";" in text:
            problems.append(f"{name}: semicolon in visible text")
        if "-" in text:
            # show a short context for manual review
            i = text.find("-")
            problems.append(f"{name}: hyphen in visible text near: ...{text[max(0,i-40):i+40].strip()}...")
    return problems

# ---------------------------------------------------------------------------
# Write everything
# ---------------------------------------------------------------------------
def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)

def main():
    files = {
        "index.html": build_home(),
        "blog/index.html": build_blog(),
        "tool/index.html": build_tool(),
        "about-us/index.html": build_about(),
        "privacy/index.html": build_privacy(),
        "terms/index.html": build_terms(),
        "contact-us/index.html": build_contact(),
        "404.html": build_404(),
    }
    for s, n, d, g in TOOLS:
        files["tool/" + s + "/index.html"] = build_tool_page(s)
    for p in BLOG_POSTS:
        files["blog/" + p["slug"] + "/index.html"] = build_article(p["slug"])
    files["faq/index.html"] = build_faq()
    files["sitemap.xml"] = build_sitemap()
    files["robots.txt"] = ROBOTS
    for rel, content in files.items():
        write(rel, content)
        print("wrote", rel)

    cov = check_related_coverage()
    print("Related tools coverage: " + ", ".join(s + "=" + str(cov[s]) for s in sorted(cov)))

    problems = check_copy({k: v for k, v in files.items() if k.endswith(".html")})
    if problems:
        print("\nCOPY CHECK WARNINGS:")
        for p in problems:
            print("  -", p)
    else:
        print("\nCopy check passed: no semicolons or hyphens in visible text.")

    # validate sitemap fields
    import xml.etree.ElementTree as ET
    tree = ET.fromstring(files["sitemap.xml"])
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    urls = tree.findall("s:url", ns)
    assert len(urls) == len(FIRST_PUBLISHED), "sitemap url count mismatch"
    for u in urls:
        assert u.find("s:loc", ns) is not None
        assert u.find("s:lastmod", ns) is not None
        assert u.find("s:priority", ns) is not None
    print(f"Sitemap validated: {len(urls)} URLs, all with lastmod and priority.")

if __name__ == "__main__":
    main()
