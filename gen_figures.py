#!/usr/bin/env python3
"""Generate article illustration SVGs in the site dark instrument style.

Each article gets three figures. SVGs are emitted to assets/img/ and referenced
from the article pages as external images, so their text never enters the
visible-copy check.
"""
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(ROOT, "assets", "img")
os.makedirs(IMG, exist_ok=True)

C = {
    "brand": "#FF5C35",
    "accent": "#E8420A",
    "ok": "#2F855A",
    "ink": "#111110",
    "muted": "#5A5A55",
    "rule": "#E4E4DF",
    "panel": "#FFFFFF",
}
MONO = "DejaVu Sans Mono, Consolas, monospace"
SANS = "DejaVu Sans, Arial, sans-serif"


def frame(kicker, title, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 450" width="800" height="450" role="img">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#F1ECE4"/></linearGradient>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{C['brand']}" stroke-opacity="0.07"/></pattern>
</defs>
<rect width="800" height="450" fill="url(#bg)"/>
<rect width="800" height="450" fill="url(#grid)"/>
<rect x="0" y="0" width="6" height="450" fill="{C['brand']}"/>
<text x="40" y="52" font-family="{MONO}" font-size="15" letter-spacing="3" fill="{C['brand']}">{kicker.upper()}</text>
<text x="40" y="98" font-family="{SANS}" font-size="34" font-weight="700" fill="{C['ink']}">{title}</text>
{body}
</svg>
'''


# ---- best wireless gaming mouse -------------------------------------------
figures = {}

figures["mouse-wireless-1"] = frame("Connection", "2.4 GHz, wired feel", f'''
<g transform="translate(60,150)">
<rect x="0" y="40" width="150" height="210" rx="70" fill="{C['rule']}" stroke="{C['brand']}" stroke-width="2"/>
<line x1="75" y1="40" x2="75" y2="140" stroke="{C['brand']}" stroke-width="2"/>
<rect x="68" y="34" width="14" height="46" rx="7" fill="{C['accent']}"/>
</g>
<g fill="none" stroke="{C['brand']}" stroke-width="3" stroke-linecap="round" opacity="0.8">
<path d="M290 220 a60 60 0 0 1 0 -120"/><path d="M315 240 a90 90 0 0 1 0 -160"/><path d="M340 260 a120 120 0 0 1 0 -200"/>
</g>
<circle cx="285" cy="160" r="9" fill="{C['brand']}"/>
<text x="430" y="150" font-family="{MONO}" font-size="20" fill="{C['muted']}">REPORT RATE</text>
<text x="430" y="230" font-family="{MONO}" font-size="72" font-weight="700" fill="{C['accent']}">1000</text>
<text x="560" y="230" font-family="{MONO}" font-size="24" fill="{C['muted']}">Hz</text>
<text x="430" y="270" font-family="{SANS}" font-size="18" fill="{C['ink']}">A dedicated link keeps input quick.</text>
''')

figures["mouse-wireless-2"] = frame("Weight", "Light enough for long sessions", f'''
<text x="60" y="150" font-family="{MONO}" font-size="16" fill="{C['muted']}">GRAMS</text>
<g font-family="{MONO}" font-size="20">
<text x="60" y="205" fill="{C['ok']}">Light</text><rect x="180" y="182" width="180" height="30" rx="6" fill="{C['ok']}"/><text x="375" y="205" fill="{C['ink']}">48 g</text>
<text x="60" y="275" fill="{C['brand']}">Balanced</text><rect x="180" y="252" width="240" height="30" rx="6" fill="{C['brand']}"/><text x="435" y="275" fill="{C['ink']}">62 g</text>
<text x="60" y="345" fill="{C['muted']}">Heavy</text><rect x="180" y="322" width="320" height="30" rx="6" fill="{C['rule']}"/><text x="515" y="345" fill="{C['ink']}">85 g</text>
</g>
<text x="60" y="410" font-family="{SANS}" font-size="18" fill="{C['ink']}">A lighter shell reduces fatigue over long play.</text>
''')

figures["mouse-wireless-3"] = frame("Tracking", "A clean, consistent path", f'''
<path d="M60 330 C 200 150, 320 380, 460 200 S 700 260, 745 160" fill="none" stroke="{C['brand']}" stroke-width="4" stroke-linecap="round"/>
<g fill="{C['accent']}">
<circle cx="60" cy="330" r="7"/><circle cx="200" cy="230" r="7"/><circle cx="340" cy="300" r="7"/>
<circle cx="480" cy="205" r="7"/><circle cx="620" cy="245" r="7"/><circle cx="745" cy="160" r="7"/>
</g>
<text x="60" y="400" font-family="{MONO}" font-size="17" fill="{C['muted']}">SENSOR SAMPLES ALONG A STEADY SWIPE</text>
''')

# ---- why is my mouse lagging ----------------------------------------------
figures["mouse-lag-1"] = frame("Symptoms", "Lag versus stutter", f'''
<text x="60" y="160" font-family="{MONO}" font-size="18" fill="{C['brand']}">LAG</text>
<path d="M60 230 L180 230 L210 300 L320 300 L360 230 L500 230 L540 300 L740 300" fill="none" stroke="{C['brand']}" stroke-width="3"/>
<text x="60" y="270" font-family="{SANS}" font-size="16" fill="{C['muted']}">Delay that grows under load</text>
<text x="60" y="350" font-family="{MONO}" font-size="18" fill="{C['accent']}">STUTTER</text>
<path d="M60 410 L120 410 L135 350 L200 350 L215 415 L280 415 L295 355 L360 355 L375 412 L740 412" fill="none" stroke="{C['accent']}" stroke-width="3"/>
''')

figures["mouse-lag-2"] = frame("Checklist", "Four checks that solve most cases", f'''
<g font-family="{SANS}" font-size="19" fill="{C['ink']}">
<g><rect x="60" y="150" width="320" height="90" rx="10" fill="{C['rule']}"/><text x="80" y="190" fill="{C['brand']}" font-family="{MONO}" font-size="16">01</text><text x="80" y="220">Charge or replace the batteries</text></g>
<g><rect x="420" y="150" width="320" height="90" rx="10" fill="{C['rule']}"/><text x="440" y="190" fill="{C['brand']}" font-family="{MONO}" font-size="16">02</text><text x="440" y="220">Move the receiver closer</text></g>
<g><rect x="60" y="270" width="320" height="90" rx="10" fill="{C['rule']}"/><text x="80" y="310" fill="{C['brand']}" font-family="{MONO}" font-size="16">03</text><text x="80" y="340">Try a different USB port</text></g>
<g><rect x="420" y="270" width="320" height="90" rx="10" fill="{C['rule']}"/><text x="440" y="310" fill="{C['brand']}" font-family="{MONO}" font-size="16">04</text><text x="440" y="340">Turn off pointer acceleration</text></g>
</g>
<text x="60" y="410" font-family="{SANS}" font-size="18" fill="{C['ink']}">Work through the simple causes first.</text>
''')

figures["mouse-lag-3"] = frame("Interference", "Keep the receiver close", f'''
<rect x="70" y="200" width="120" height="170" rx="50" fill="{C['rule']}" stroke="{C['brand']}" stroke-width="2"/>
<circle cx="360" cy="285" r="14" fill="{C['brand']}"/>
<g fill="none" stroke="{C['accent']}" stroke-width="3" stroke-dasharray="8 8" opacity="0.8">
<path d="M215 285 a145 90 0 0 1 0 0"/><circle cx="360" cy="285" r="70"/><circle cx="360" cy="285" r="110"/>
</g>
<text x="430" y="250" font-family="{MONO}" font-size="18" fill="{C['muted']}">USB 3 PORTS AND CROWDED</text>
<text x="430" y="282" font-family="{MONO}" font-size="18" fill="{C['muted']}">RADIO BANDS CAN ADD NOISE</text>
<text x="430" y="330" font-family="{SANS}" font-size="18" fill="{C['ink']}">A short gap to the receiver helps.</text>
''')

# ---- polling rate ---------------------------------------------------------
figures["poll-1"] = frame("125 Hz", "One report every eight milliseconds", f'''
<text x="60" y="160" font-family="{MONO}" font-size="18" fill="{C['muted']}">0 ms</text>
<text x="700" y="160" font-family="{MONO}" font-size="18" fill="{C['muted']}">40 ms</text>
<line x1="60" y1="220" x2="740" y2="220" stroke="{C['rule']}" stroke-width="2"/>
<g fill="{C['brand']}">
<circle cx="60" cy="220" r="8"/><circle cx="230" cy="220" r="8"/><circle cx="400" cy="220" r="8"/>
<circle cx="570" cy="220" r="8"/><circle cx="740" cy="220" r="8"/>
</g>
<text x="60" y="300" font-family="{SANS}" font-size="20" fill="{C['ink']}">Five updates across the window.</text>
<text x="60" y="390" font-family="{MONO}" font-size="60" font-weight="700" fill="{C['brand']}">8 ms</text>
<text x="220" y="390" font-family="{SANS}" font-size="18" fill="{C['muted']}">between each report</text>
''')

figures["poll-2"] = frame("1000 Hz", "One report every millisecond", f'''
<line x1="60" y1="220" x2="740" y2="220" stroke="{C['rule']}" stroke-width="2"/>
<g fill="{C['accent']}">
<circle cx="80" cy="220" r="5"/><circle cx="120" cy="220" r="5"/><circle cx="160" cy="220" r="5"/><circle cx="200" cy="220" r="5"/>
<circle cx="240" cy="220" r="5"/><circle cx="280" cy="220" r="5"/><circle cx="320" cy="220" r="5"/><circle cx="360" cy="220" r="5"/>
<circle cx="400" cy="220" r="5"/><circle cx="440" cy="220" r="5"/><circle cx="480" cy="220" r="5"/><circle cx="520" cy="220" r="5"/>
<circle cx="560" cy="220" r="5"/><circle cx="600" cy="220" r="5"/><circle cx="640" cy="220" r="5"/><circle cx="680" cy="220" r="5"/><circle cx="720" cy="220" r="5"/>
</g>
<text x="60" y="300" font-family="{SANS}" font-size="20" fill="{C['ink']}">Many more updates across the same window.</text>
<text x="60" y="390" font-family="{MONO}" font-size="60" font-weight="700" fill="{C['accent']}">1 ms</text>
<text x="200" y="390" font-family="{SANS}" font-size="18" fill="{C['muted']}">between each report</text>
''')

figures["poll-3"] = frame("Smoothness", "More updates, smoother motion", f'''
<path d="M60 340 L140 340 L140 280 L220 280 L220 220 L300 220 L300 160 L380 160" fill="none" stroke="{C['muted']}" stroke-width="3"/>
<path d="M440 340 C 520 330, 560 250, 640 210 S 720 160, 740 155" fill="none" stroke="{C['brand']}" stroke-width="4" stroke-linecap="round"/>
<text x="60" y="390" font-family="{MONO}" font-size="17" fill="{C['muted']}">LOW RATE: VISIBLE STEPS</text>
<text x="440" y="390" font-family="{MONO}" font-size="17" fill="{C['brand']}">HIGH RATE: SMOOTHER</text>
''')

# ---- double clicking ------------------------------------------------------
figures["double-1"] = frame("Cause", "Worn switch bounce", f'''
<rect x="70" y="180" width="180" height="120" rx="10" fill="{C['rule']}" stroke="{C['brand']}" stroke-width="2"/>
<line x1="100" y1="240" x2="220" y2="240" stroke="{C['accent']}" stroke-width="4"/>
<circle cx="160" cy="240" r="10" fill="{C['accent']}"/>
<path d="M300 300 L330 300 L330 230 L360 230 L360 275 L390 275 L390 220 L420 220 L420 260 L740 260" fill="none" stroke="{C['accent']}" stroke-width="3"/>
<text x="300" y="340" font-family="{MONO}" font-size="17" fill="{C['muted']}">ONE PRESS CAN REGISTER TWICE</text>
<text x="60" y="410" font-family="{SANS}" font-size="18" fill="{C['ink']}">Contacts make and break before settling.</text>
''')

figures["double-2"] = frame("Gap test", "A healthy gap follows your rhythm", f'''
<g font-family="{MONO}" font-size="18">
<text x="60" y="170" fill="{C['ok']}">GOOD</text>
<rect x="180" y="145" width="80" height="34" fill="{C['ok']}"/><rect x="280" y="145" width="86" height="34" fill="{C['ok']}"/><rect x="386" y="145" width="78" height="34" fill="{C['ok']}"/>
<text x="60" y="300" fill="{C['fail'] if 'fail' in C else C['accent']}">FAULT</text>
<rect x="180" y="275" width="90" height="34" fill="{C['accent']}"/><rect x="290" y="275" width="14" height="34" fill="{C['accent']}"/><rect x="324" y="275" width="96" height="34" fill="{C['accent']}"/>
</g>
<text x="60" y="400" font-family="{SANS}" font-size="18" fill="{C['ink']}">A very short gap points to switch bounce.</text>
''')

figures["double-3"] = frame("Fix", "Clean, then replace if needed", f'''
<g font-family="{SANS}" font-size="19" fill="{C['ink']}">
<circle cx="100" cy="220" r="34" fill="{C['brand']}"/><text x="86" y="230" font-family="{MONO}" font-size="24" fill="#FFFFFF">1</text><text x="160" y="228">Clean around the button edge</text>
<circle cx="100" cy="310" r="34" fill="{C['brand']}"/><text x="86" y="320" font-family="{MONO}" font-size="24" fill="#FFFFFF">2</text><text x="160" y="318">Press to work debris loose</text>
<circle cx="100" cy="400" r="30" fill="{C['accent']}"/><text x="88" y="408" font-family="{MONO}" font-size="22" fill="#FFFFFF">3</text><text x="160" y="406">Replace the switch if it persists</text>
</g>
''')

# ---- scroll wheel -----------------------------------------------------------
figures["wheel-1"] = frame("Directions", "Scroll up and down to count every step", f'''
<rect x="70" y="140" width="150" height="170" rx="22" fill="{C['rule']}" stroke="{C['brand']}" stroke-width="2"/>
<rect x="60" y="172" width="170" height="54" rx="27" fill="{C['panel']}" stroke="{C['brand']}" stroke-width="2"/>
<circle cx="145" cy="199" r="12" fill="{C['accent']}"/>
<path d="M145 118 L145 148" stroke="{C['brand']}" stroke-width="4" stroke-linecap="round"/>
<path d="M136 130 L145 116 L154 130" fill="none" stroke="{C['brand']}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
<text x="145" y="104" font-family="{MONO}" font-size="20" fill="{C['brand']}" text-anchor="middle">UP</text>
<path d="M145 250 L145 280" stroke="{C['brand']}" stroke-width="4" stroke-linecap="round"/>
<path d="M136 280 L145 294 L154 280" fill="none" stroke="{C['brand']}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
<text x="145" y="324" font-family="{MONO}" font-size="20" fill="{C['brand']}" text-anchor="middle">DOWN</text>
<text x="310" y="196" font-family="{MONO}" font-size="19" fill="{C['muted']}">EACH NOTCH SENDS ONE EVENT</text>
<text x="310" y="228" font-family="{SANS}" font-size="19" fill="{C['ink']}">Scroll slowly, then fast, then up again.</text>
<text x="310" y="274" font-family="{MONO}" font-size="19" fill="{C['muted']}">WATCH THE COUNTERS IN THE PANEL</text>
<text x="310" y="318" font-family="{SANS}" font-size="18" fill="{C['ink']}">The page stays still while you test.</text>
''')

figures["wheel-2"] = frame("Health", "A clean scroll versus reverse jumps", f'''
<text x="60" y="150" font-family="{MONO}" font-size="18" fill="{C['ok']}">HEALTHY</text>
<path d="M60 228 L150 228 L190 192 L270 192 L310 228 L390 228 L430 192 L510 192 L550 228 L740 228" fill="none" stroke="{C['ok']}" stroke-width="3"/>
<text x="60" y="262" font-family="{SANS}" font-size="16" fill="{C['ink']}">Every step lands in the same direction.</text>
<text x="60" y="330" font-family="{MONO}" font-size="18" fill="{C['accent']}">FAULTY</text>
<path d="M60 400 L150 400 L190 364 L270 364 L310 400 L350 400 L372 438 L394 400 L430 400 L470 364 L550 364 L590 400 L740 400" fill="none" stroke="{C['accent']}" stroke-width="3"/>
<text x="60" y="434" font-family="{SANS}" font-size="16" fill="{C['ink']}">A spike the wrong way points to a worn encoder.</text>
''')

for name, svg in figures.items():
    with open(os.path.join(IMG, name + ".svg"), "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote", name + ".svg")

print("total", len(figures), "figures")
