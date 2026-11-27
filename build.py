#!/usr/bin/env python3
"""
mouseclicktest.net static site generator.

Pure static HTML/CSS/JS output. No framework, no build step at runtime.
This script is the single source of truth for shared layout, page data and
the FIRST_PUBLISHED map that locks sitemap lastmod values.

Usage:  python build.py
"""
import os, json, html

ROOT = os.path.dirname(os.path.abspath(__file__))
DOMAIN = "https://mouseclicktest.net"
EMAIL = "contact@mouseclicktest.net"
TODAY = "2026-11-27"

# ---------------------------------------------------------------------------
# LOCKED first-publish dates. lastmod reads ONLY from this table, never from
# file mtime. When a new page goes live, add one line here and never edit it.
# ---------------------------------------------------------------------------
FIRST_PUBLISHED = {
    "/":             "2026-11-27",
    "/blog/":        "2026-11-27",
    "/tool/":        "2026-11-27",
    "/about-us/":    "2026-11-27",
    "/privacy/":     "2026-11-27",
    "/terms/":       "2026-11-27",
    "/contact-us/":  "2026-11-27",
}

PRIORITY = {
    "/": 1.0,
    "/blog/": 0.8,
    "/tool/": 0.8,
    "/about-us/": 0.4,
    "/privacy/": 0.4,
    "/terms/": 0.4,
    "/contact-us/": 0.4,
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
    ("clicks-per-minute-test", "Clicks Per Minute", "Count how many clicks you can make in a timed round for either mouse button.", "CP"),
    ("mouse-accuracy-test", "Accuracy Test", "Practice precise pointing with a live target and review how close your clicks land.", "AC"),
    ("right-click-cps-test", "Right Click CPS", "A speed test dedicated to the right mouse button with a clean live readout.", "RC"),
    ("psa-method-calculator", "PSA Method Calculator", "Work out a consistent sensitivity using the PSA method used by FPS players.", "PS"),
]

# ---------------------------------------------------------------------------
# Shared components
# ---------------------------------------------------------------------------
def favicon():
    return '<link rel="icon" type="image/png" href="/assets/img/favicon.png">'

def head(title, desc, path, extra=""):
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
<meta name="theme-color" content="#0b0f16">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Semi+Condensed:wght@600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/style.css">
{extra}
</head>
<body>'''

def logo():
    return f'''<a class="brand" href="/" aria-label="MouseClickTest home">
<img src="/assets/img/favicon.png" alt="">
<span class="brand-name">mouse<b>click</b>test</span>
</a>'''

def header(active):
    def cls(name):
        return ' class="active"' if active == name else ""
    return f'''<header class="site-header">
<div class="wrap header-inner">
{logo()}
<button class="menu-btn" aria-label="Toggle menu" aria-expanded="false"><span></span><span></span><span></span></button>
<nav class="nav" id="primary-nav" aria-label="Main navigation">
<a href="/"{cls('home')}>Home</a>
<a href="/blog/"{cls('blog')}>Blog</a>
<a href="/tool/"{cls('tool')}>Tools</a>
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

def footer():
    return f'''<footer class="site-footer">
<div class="wrap">
<div class="footer-grid">
<div class="footer-brand">
{logo()}
<p>A practical mouse test and buying guide site. Measure your setup in the browser and read clear guides on sensitivity, polling rate and choosing a mouse.</p>
</div>
<div class="footer-col">
<h4>Explore</h4>
<ul>
<li><a href="/">Home</a></li>
<li><a href="/blog/">Blog</a></li>
<li><a href="/tool/">Tools</a></li>
</ul>
</div>
<div class="footer-col">
<h4>More</h4>
<ul>
<li><a href="/about-us/">About Us</a></li>
<li><a href="/privacy/">Privacy Policy</a></li>
<li><a href="/contact-us/">Contact Us</a></li>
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
<script src="/assets/js/main.js"></script>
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

def page(title, desc, path, active, crumbs, body, extra_head=""):
    ld_blocks = extra_head
    return head(title, desc, path) + header(active) + breadcrumb(crumbs) + body + footer()

# ---------------------------------------------------------------------------
# Sitemap generator
# ---------------------------------------------------------------------------
def build_sitemap():
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path, date in FIRST_PUBLISHED.items():
        loc = DOMAIN + path
        pr = PRIORITY[path]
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
{''.join(f'''<article class="tool-card">
<div class="glyph">{g}</div>
<h3><a href="/tool/{s}/">{html.escape(n)}</a></h3>
<p>{html.escape(d)}</p>
<span class="go">Open tool &rarr;</span>
</article>''' for s, n, d, g in TOOLS[:6])}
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
<div class="features">
<div class="feature"><span class="n">01 / LOCAL</span><h3>Runs in your browser</h3><p>Every test uses your own input device. Nothing is recorded, stored or sent to a server.</p></div>
<div class="feature"><span class="n">02 / CLEAR</span><h3>Numbers you can verify</h3><p>Readouts show the measurement behind each result, with plain language on what it means.</p></div>
<div class="feature"><span class="n">03 / USEFUL</span><h3>Guides that help</h3><p>From double clicking to DPI and polling rate, our guides turn a test result into a next step.</p></div>
</div>
</div></section>

<section class="cta-band"><div class="wrap inner">
<div><h2>Ready to test your mouse?</h2><p>Pick a tool and get a reading in seconds.</p></div>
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
    cards = "".join(f'''<article class="post-card">
<div class="post-thumb">{p['glyph']}</div>
<div class="post-body">
<div class="post-meta"><span class="cat">{html.escape(p['cat'])}</span><span>{p['date']}</span></div>
<h3><a href="/blog/{p['slug']}/">{html.escape(p['title'])}</a></h3>
<p>{html.escape(p['excerpt'])}</p>
<span class="more">Read article &rarr;</span>
</div>
</article>''' for p in BLOG_POSTS)
    body = f'''<main>
<div class="page-head wrap">
<span class="kicker">The blog</span>
<h1>Guides for a better mouse setup</h1>
<p class="sub">Buying advice, troubleshooting steps and plain language explanations of the settings that affect how your mouse feels. Every guide is written to be used, not just read.</p>
</div>
<section class="section" style="border-top:0;padding-top:1rem"><div class="wrap">
<div class="grid-3">{cards}</div>
</div></section>
<section class="cta-band"><div class="wrap inner">
<div><h2>Want to measure instead of read?</h2><p>Our browser tools give you a reading in seconds.</p></div>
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
    return page(title, desc, "/blog/", "blog", crumbs, body, ld_blocks)

def build_tool():
    title = "Free Mouse Test Tools Online | MouseClickTest"
    desc = "A free set of mouse tests you can run in the browser. Check DPI, polling rate, click speed, double clicking, scroll wheels and sensitivity with no install."
    crumbs = [("Home", "/"), ("Tools", None)]
    cards = "".join(f'''<article class="tool-card soon">
<div class="glyph">{g}</div>
<h3><a href="/tool/{s}/">{html.escape(n)}</a> <span class="tag-soon">soon</span></h3>
<p>{html.escape(d)}</p>
<span class="go">Tool page &rarr;</span>
</article>''' for s, n, d, g in TOOLS)
    body = f'''<main>
<div class="page-head wrap">
<span class="kicker">Tool library</span>
<h1>Test every part of your mouse</h1>
<p class="sub">Pick a tool below to measure a specific behaviour. Every test runs locally in your browser, needs no download and keeps your input on your device.</p>
</div>
<section class="section" style="border-top:0;padding-top:1rem"><div class="wrap">
<div class="grid-3">{cards}</div>
<div class="note" style="margin-top:1.8rem"><strong>Note.</strong> Individual tool pages are being prepared and will be published shortly. The full list is shown here so you can see what is coming.</div>
</div></section>
<section class="cta-band"><div class="wrap inner">
<div><h2>Not sure where to start?</h2><p>Read a guide to learn what each measurement means.</p></div>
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
    return page(title, desc, "/tool/", "tool", crumbs, body, ld_blocks)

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
        "sitemap.xml": build_sitemap(),
        "robots.txt": ROBOTS,
    }
    for rel, content in files.items():
        write(rel, content)
        print("wrote", rel)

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
