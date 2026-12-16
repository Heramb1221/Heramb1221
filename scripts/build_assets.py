#!/usr/bin/env python3
"""
Builds every SVG in ../assets for the "Explorer's Atlas" profile README.

Edit the DATA blocks (CARDS, ARENA, PASSPORT_ROWS, ...) and re-run:

    python scripts/build_assets.py

No dependencies beyond the standard library.
"""
import math
import os
import random
from html import escape
from xml.etree import ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "assets"))
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- tokens ---
INK, INK2 = "#0b1c2b", "#07141f"      # deep sea ink
AMBER, BRASS = "#f2a93b", "#c98a1f"   # same amber family as the portfolio
PARCH = "#efe6d0"                     # chart paper
LAGOON = "#44c2b3"                    # done / live
BUOY = "#ff6b57"                      # in progress
FOG = "#8fa9ba"                       # secondary text

SERIF = "'Iowan Old Style','Palatino Linotype',Palatino,'Book Antiqua',Georgia,serif"
SANS = "-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"
MONO = "'JetBrains Mono','SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

esc = lambda s: escape(str(s), quote=True)

DEFS = f"""<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#10304a"/><stop offset="1" stop-color="{INK2}"/></linearGradient>
<radialGradient id="glow" cx=".12" cy="1" r=".9"><stop offset="0" stop-color="{AMBER}" stop-opacity=".2"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></radialGradient>"""

BASE_CSS = (
    f".st{{fill:{PARCH};opacity:.5;animation:tw 4s ease-in-out infinite}}"
    "@keyframes tw{0%,100%{opacity:.15}50%{opacity:.9}}"
    "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
)


def svg(w, h, title, desc, body, css="", defs=""):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">
<title id="t">{esc(title)}</title><desc id="d">{esc(desc)}</desc>
<defs>{DEFS}{defs}</defs>
<style>{BASE_CSS}{css}</style>
{body}
</svg>
"""


def save(name, content):
    ET.fromstring(content.encode("utf-8"))  # fail loudly on malformed XML
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", name, f"({len(content) / 1024:.1f} KB)")


def panel(w, h, r=22, border=True):
    s = (f'<rect width="{w}" height="{h}" rx="{r}" fill="url(#bg)"/>'
         f'<rect width="{w}" height="{h}" rx="{r}" fill="url(#glow)"/>')
    if border:
        s += (f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="{r - 1}" fill="none" '
              f'stroke="{AMBER}" stroke-opacity=".28" stroke-width="1.5"/>')
    return s


def stars(w, ymax, n, seed):
    rnd = random.Random(seed)
    out = []
    for _ in range(n):
        x, y = rnd.uniform(14, w - 14), rnd.uniform(10, ymax)
        r = rnd.choice([0.8, 1, 1.2, 1.6])
        out.append(f'<circle class="st" cx="{x:.0f}" cy="{y:.0f}" r="{r}" '
                   f'style="animation-delay:-{rnd.uniform(0, 6):.1f}s;animation-duration:{rnd.uniform(3, 7):.1f}s"/>')
    return "".join(out)


def bez(p0, p1, p2, p3, t):
    u = 1 - t
    x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
    y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
    return x, y


def compass(cx, cy, r, spin=60, label=True):
    p = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{AMBER}" stroke-opacity=".45" stroke-width="1.5"/>']
    ticks = []
    for deg in range(0, 360, 10):
        ln = 16 if deg % 90 == 0 else (11 if deg % 30 == 0 else 6)
        a = math.radians(deg)
        ticks.append(
            f'<line x1="{cx + (r - 2) * math.sin(a):.1f}" y1="{cy - (r - 2) * math.cos(a):.1f}" '
            f'x2="{cx + (r - 2 - ln) * math.sin(a):.1f}" y2="{cy - (r - 2 - ln) * math.cos(a):.1f}"/>')
    p.append(f'<g stroke="{PARCH}" stroke-opacity=".55" stroke-width="1.2">{"".join(ticks)}'
             f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" '
             f'dur="{spin}s" repeatCount="indefinite"/></g>')
    p.append(f'<circle cx="{cx}" cy="{cy}" r="{r * .66:.1f}" fill="none" stroke="{FOG}" stroke-opacity=".3" stroke-dasharray="2 6"/>')

    def star(long_r, short_r, rot, fill, op):
        pts = []
        for k in range(8):
            a = math.radians(rot + k * 45)
            rr = long_r if k % 2 == 0 else short_r
            pts.append(f"{cx + rr * math.sin(a):.1f},{cy - rr * math.cos(a):.1f}")
        return f'<polygon points="{" ".join(pts)}" fill="{fill}" fill-opacity="{op}"/>'

    p.append(star(r * .62, r * .14, 45, FOG, .35))
    p.append(star(r * .8, r * .16, 0, AMBER, .92))
    p.append(f'<circle cx="{cx}" cy="{cy}" r="{r * .05:.1f}" fill="{INK}"/>')
    if label:
        p.append(f'<text x="{cx}" y="{cy - r - 10}" text-anchor="middle" font-family="{SERIF}" font-style="italic" '
                 f'font-size="{max(14, r * .16):.0f}" fill="{AMBER}">N</text>')
    return "".join(p)


# ---------------------------------------------------------------- banner ---
def banner():
    W, H = 1280, 400
    cx, cy, cr = 1060, 195, 118
    P = [(50, 355), (330, 250), (560, 390), (930, 225)]
    route = f"M{P[0][0]},{P[0][1]} C{P[1][0]},{P[1][1]} {P[2][0]},{P[2][1]} {P[3][0]},{P[3][1]}"
    pins = "".join(
        f'<circle cx="{x:.0f}" cy="{y:.0f}" r="5" fill="{INK}" stroke="{AMBER}" stroke-width="2"/>'
        for x, y in (bez(*P, t) for t in (.12, .3, .46, .62, .78, .92)))
    grid = "".join(f'<line x1="{x}" y1="0" x2="{x}" y2="{H}"/>' for x in range(64, W, 64))
    grid += "".join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}"/>' for y in range(64, H, 64))
    rings = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{FOG}" stroke-opacity=".16" stroke-dasharray="1 7" stroke-linecap="round"/>'
                    for r in (165, 215, 265, 320))
    lines = [
        "The Explorer: web, mobile, desktop and AI.",
        "I debug like a detective: question everything, trust nothing.",
        "Good UI is a form of respect for the user.",
        "Open to internships and full-time SDE roles.",
    ]
    taglines = "".join(
        f'<text class="tg{" tg0" if i == 0 else ""}" x="70" y="244" font-family="{SERIF}" font-style="italic" font-size="27" '
        f'fill="{PARCH}" style="animation-delay:{i * 5}s">{esc(t)}</text>' for i, t in enumerate(lines))
    body = f"""
<clipPath id="c"><rect width="{W}" height="{H}" rx="22"/></clipPath>
{panel(W, H)}
<g clip-path="url(#c)">
<g stroke="{PARCH}" stroke-opacity=".045">{grid}</g>
{stars(W, 300, 70, 7)}
{rings}
<path d="{route}" fill="none" stroke="{AMBER}" stroke-opacity=".75" stroke-width="2" stroke-dasharray="1 9" stroke-linecap="round"/>
{pins}
<circle r="5.5" fill="{AMBER}"><animateMotion dur="9s" repeatCount="indefinite" path="{route}"/></circle>
{compass(cx, cy, cr, 70)}
</g>
<text x="70" y="96" font-family="{SERIF}" font-style="italic" font-size="20" fill="{AMBER}">Fourth-year computer engineer, writing from Jalgaon, Maharashtra</text>
<text x="68" y="190" font-family="{SERIF}" font-weight="700" font-size="84" fill="{PARCH}">Heramb Chaudhari</text>
{taglines}
<text x="70" y="286" font-family="{SANS}" font-size="16" fill="{FOG}">Next.js, React Native, Node.js, Spring Boot, Gemini and a lot of coffee.</text>
"""
    css = (".tg{opacity:0;animation:cyc 20s infinite}"
           "@keyframes cyc{0%{opacity:0;transform:translateY(8px)}3%{opacity:1;transform:translateY(0)}"
           "22%{opacity:1;transform:translateY(0)}25%{opacity:0;transform:translateY(-6px)}100%{opacity:0}}"
           "@media (prefers-reduced-motion:reduce){.tg0{opacity:1!important}}")
    save("banner.svg", svg(W, H, "Heramb Chaudhari, the Explorer",
                           "Fourth-year computer engineer from Jalgaon, Maharashtra. Builds across web, mobile, desktop and AI. "
                           "Open to internships and full-time SDE roles.", body, css))


# --------------------------------------------------------------- divider ---
def divider():
    W, H = 1280, 44
    body = f"""
<g fill="none" stroke="{BRASS}" stroke-linecap="round" stroke-width="2" stroke-dasharray="1 10" class="flow">
<line x1="140" y1="22" x2="606" y2="22"/><line x1="674" y1="22" x2="1140" y2="22"/></g>
<g transform="translate(640 22)"><rect x="-7" y="-7" width="14" height="14" transform="rotate(45)" fill="{BRASS}"/>
<circle r="14" fill="none" stroke="{BRASS}" stroke-opacity=".5"><animate attributeName="r" values="10;22" dur="3.2s" repeatCount="indefinite"/>
<animate attributeName="stroke-opacity" values=".6;0" dur="3.2s" repeatCount="indefinite"/></circle></g>"""
    css = ".flow{animation:fl 3s linear infinite}@keyframes fl{to{stroke-dashoffset:-22}}"
    save("divider.svg", svg(W, H, "Section divider", "A dotted route line with a diamond waypoint in the middle.", body, css))


# ----------------------------------------------------------------- cards ---
# (file, name, status, pitch lines, stack, kicker)
CARDS = [
    ("coditor", "Coditor", "complete",
     ["Browser-based code editor for 10+ languages with",
      "real-time execution, community snippet sharing",
      "and a Pro tier."],
     ["Next.js 15", "Convex", "Monaco", "Clerk", "LemonSqueezy"],
     "Write it, run it, share it, all in one tab."),
    ("reverie", "Reverie", "live",
     ["A private emotional archive: journaling, mood",
      "analytics, AI weekly reflections and time-locked",
      "memory capsules on web and mobile."],
     ["Next.js", "React Native", "Expo", "MongoDB", "Gemini"],
     "A quiet place to keep your days."),
    ("heartwave", "Heartwave", "in progress",
     ["Collaborative music listening: synced YouTube",
      "playback across rooms, kept aligned by Socket.IO",
      "and server-side dead reckoning."],
     ["React", "Node.js", "Socket.IO", "Clerk", "Stripe"],
     "Same song, same second, different cities."),
    ("latex-report-studio", "LaTeX Report Studio", "complete",
     ["Write LaTeX reports in the browser: Monaco editor,",
      "PDF compilation, Gemini assistance, draw.io",
      "diagrams and cloud-stored projects."],
     ["Next.js 15", "MongoDB Atlas", "AWS S3", "Monaco", "Gemini"],
     "Reports without the toolchain headache."),
    ("loomcv", "LoomCV", "live",
     ["AI-powered resume builder SaaS with live preview,",
      "Stripe billing on a freemium model and a separate",
      "companion ATS Scorer."],
     ["Next.js 15", "React 19", "Clerk", "Prisma", "PostgreSQL", "Gemini", "Stripe"],
     "Weave a resume that gets past the bots."),
    ("conversecloud", "ConverseCloud", "live",
     ["Real-time language exchange: live chat, WebRTC",
      "video calls and a social friend system on top",
      "of Stream SDK."],
     ["React 19", "Node.js", "MongoDB", "Stream SDK", "WebRTC"],
     "Practise a language with someone who speaks it."),
]


def chips(items, x0, y0, maxx):
    out, x, y = [], x0, y0
    for it in items:
        w = len(it) * 6.9 + 20
        if x + w > maxx:
            x, y = x0, y + 32
        out.append(f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="24" rx="12" fill="{PARCH}" fill-opacity=".07" '
                   f'stroke="{PARCH}" stroke-opacity=".2"/>'
                   f'<text x="{x + w / 2:.0f}" y="{y + 16}" text-anchor="middle" font-family="{MONO}" font-size="11.5" fill="{PARCH}">{esc(it)}</text>')
        x += w + 8
    return "".join(out)


def card(fname, name, status, pitch, stack, kicker):
    W, H = 520, 290
    col = BUOY if status == "in progress" else LAGOON
    ping = "1.6s" if status == "in progress" else "3s"
    cw = len(status) * 7 + 24
    size = 30 if len(name) <= 13 else 25
    contours = "".join(
        f'<ellipse cx="470" cy="262" rx="{r * 1.3:.0f}" ry="{r}" fill="none" stroke="{FOG}" stroke-opacity=".13"/>'
        for r in (36, 64, 92, 120))
    ptxt = "".join(f'<text x="30" y="{100 + i * 23}" font-family="{SANS}" font-size="15" fill="{PARCH}" fill-opacity=".9">{esc(t)}</text>'
                   for i, t in enumerate(pitch))
    body = f"""
<clipPath id="c"><rect width="{W}" height="{H}" rx="16"/></clipPath>
{panel(W, H, 16)}
<g clip-path="url(#c)">{contours}</g>
<circle cx="36" cy="38" r="5" fill="{col}"/>
<circle cx="36" cy="38" r="5" fill="none" stroke="{col}"><animate attributeName="r" values="5;20" dur="{ping}" repeatCount="indefinite"/>
<animate attributeName="opacity" values=".8;0" dur="{ping}" repeatCount="indefinite"/></circle>
<text x="58" y="48" font-family="{SERIF}" font-weight="700" font-size="{size}" fill="{PARCH}">{esc(name)}</text>
<rect x="{W - 28 - cw}" y="26" width="{cw}" height="26" rx="13" fill="{col}" fill-opacity=".14" stroke="{col}" stroke-opacity=".7"/>
<text x="{W - 28 - cw / 2}" y="43.5" text-anchor="middle" font-family="{SANS}" font-weight="600" font-size="12" fill="{col}">{esc(status)}</text>
<line x1="30" y1="70" x2="{W - 30}" y2="70" stroke="{AMBER}" stroke-opacity=".3" stroke-dasharray="2 5"/>
{ptxt}
{chips(stack, 30, 176, W - 30)}
<text x="30" y="270" font-family="{SERIF}" font-style="italic" font-size="16" fill="{AMBER}">{esc(kicker)}</text>
"""
    save(f"card-{fname}.svg", svg(W, H, f"{name}, {status}", " ".join(pitch) + " Built with " + ", ".join(stack) + ".", body))


# -------------------------------------------------------------- passport ---
PASSPORT_ROWS = [
    ("Name", "Heramb Chaudhari", "CGPA", "8.98"),
    ("Studying", "B.E. Computer Engineering, 4th year", "Home port", "Jalgaon, Maharashtra, India"),
    ("College, Shirpur", "R.C. Patel Institute of Technology", "Guild", "ACM Student Chapter RCPIT, Treasurer"),
    ("Quests", "Hacktoberfest 2023 and 2024", "Visa status", "Open to internships and full-time roles"),
]


def passport():
    W, H = 1000, 362
    fields = []
    for i, (l1, v1, l2, v2) in enumerate(PASSPORT_ROWS):
        y = 62 + i * 64
        for x, l, v in ((270, l1, v1), (650, l2, v2)):
            fields.append(f'<text x="{x}" y="{y}" font-family="{SERIF}" font-style="italic" font-size="13.5" fill="{FOG}">{esc(l)}</text>'
                          f'<text x="{x}" y="{y + 25}" font-family="{SERIF}" font-size="16" fill="{PARCH}">{esc(v)}</text>')
    mrz1 = "P<IND<CHAUDHARI<<HERAMB".ljust(70, "<")
    mrz2 = "EXPLORER<<WEB<MOBILE<DESKTOP<AI".ljust(70, "<")
    body = f"""
<clipPath id="c"><rect width="{W}" height="{H}" rx="20"/></clipPath>
{panel(W, H, 20)}
<g clip-path="url(#c)">{stars(W, 300, 34, 11)}</g>
{compass(130, 150, 78, 80)}
<text x="130" y="268" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="22" fill="{AMBER}">The Explorer</text>
<text x="130" y="292" text-anchor="middle" font-family="{SANS}" font-size="13" fill="{FOG}">web, mobile, desktop, AI</text>
<line x1="236" y1="34" x2="236" y2="296" stroke="{AMBER}" stroke-opacity=".25" stroke-dasharray="2 6"/>
{"".join(fields)}
<g transform="rotate(-14 905 88)"><circle cx="905" cy="88" r="46" fill="none" stroke="{BUOY}" stroke-width="2.5" stroke-opacity=".85"/>
<circle cx="905" cy="88" r="39" fill="none" stroke="{BUOY}" stroke-width="1" stroke-opacity=".6"/>
<text x="905" y="85" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-weight="700" font-size="19" fill="{BUOY}" fill-opacity=".9">open to</text>
<text x="905" y="106" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-weight="700" font-size="19" fill="{BUOY}" fill-opacity=".9">work</text>
<animate attributeName="opacity" values="1;.55;1" dur="4s" repeatCount="indefinite"/></g>
<line x1="30" y1="306" x2="{W - 30}" y2="306" stroke="{AMBER}" stroke-opacity=".2"/>
<text x="40" y="332" font-family="{MONO}" font-size="16" letter-spacing="1" fill="{FOG}" fill-opacity=".6" xml:space="preserve">{esc(mrz1)}</text>
<text x="40" y="350" font-family="{MONO}" font-size="16" letter-spacing="1" fill="{FOG}" fill-opacity=".6" xml:space="preserve">{esc(mrz2)}</text>
"""
    desc = "; ".join(f"{a}: {b}; {c}: {d}" for a, b, c, d in PASSPORT_ROWS)
    save("passport.svg", svg(W, H, "Explorer's passport for Heramb Chaudhari", desc, body))


# ------------------------------------------------------------------- log ---
def log():
    W, H = 900, 282
    rows = [
        ("heartwave", "building", BUOY, "collaborative music rooms · React + Socket.IO"),
        ("pomowl", "building", BUOY, "cozy focus app · React Native + Node.js"),
        (".NET", "learning", AMBER, "the next hill to climb"),
        ("next step", "open", LAGOON, "internships, full-time SDE roles and collabs"),
    ]
    out = []
    delay = 0.0

    def line(y, inner):
        nonlocal delay
        s = f'<g class="ln" style="animation-delay:{delay:.1f}s">{inner}</g>'
        delay += 0.7
        return s

    out.append(line(86, f'<text x="34" y="86" font-family="{MONO}" font-size="14.5" fill="{AMBER}">$ explorer status</text>'))
    for i, (n, s, c, d) in enumerate(rows):
        y = 120 + i * 30
        out.append(line(y, f'<text x="34" y="{y}" font-family="{MONO}" font-size="14.5" font-weight="700" fill="{PARCH}">{esc(n)}</text>'
                           f'<text x="190" y="{y}" font-family="{MONO}" font-size="14.5" fill="{c}">{esc(s)}</text>'
                           f'<text x="300" y="{y}" font-family="{MONO}" font-size="14.5" fill="{FOG}">{esc(d)}</text>'))
    out.append(line(246, f'<text x="34" y="246" font-family="{MONO}" font-size="14.5" fill="{FOG}" fill-opacity=".8">coffee: critical · sleep: negotiable · creativity: online</text>'
                         f'<rect class="cur" x="540" y="233" width="9" height="16" fill="{AMBER}"/>'))
    body = f"""
{panel(W, H, 16)}
<circle cx="30" cy="28" r="6" fill="{BUOY}"/><circle cx="50" cy="28" r="6" fill="{AMBER}"/><circle cx="70" cy="28" r="6" fill="{LAGOON}"/>
<text x="96" y="33" font-family="{SERIF}" font-style="italic" font-size="15" fill="{FOG}">expedition log</text>
<line x1="20" y1="50" x2="{W - 20}" y2="50" stroke="{AMBER}" stroke-opacity=".22"/>
{"".join(out)}
"""
    css = (".ln{animation:rv 18s infinite backwards}"
           "@keyframes rv{0%{opacity:0}2%{opacity:1}92%{opacity:1}96%{opacity:0}100%{opacity:0}}"
           ".cur{animation:bl 1s steps(1) infinite}@keyframes bl{50%{opacity:0}}"
           "@media (prefers-reduced-motion:reduce){.ln{opacity:1!important}}")
    desc = "Heartwave and Pomowl are in progress, learning .NET, open to internships, full-time SDE roles and collaborations."
    save("log.svg", svg(W, H, "Expedition log: what I am doing right now", desc, body, css))


# ----------------------------------------------------------------- arena ---
# (file, platform, handle, accent, badge, line, optional (number, label))
ARENA = [
    ("leetcode", "LeetCode", "Heramb1221", "#FFA116", "LC", "One more problem. Just one.", None),
    ("gfg", "GeeksforGeeks", "hchaudha9yw1", "#2F8D46", "GfG", "Concepts first, then the code.", None),
    ("codechef", "CodeChef", "heramb1221", "#C9975B", "CC", "Contest nights, headphones on.", None),
    ("hackerrank", "HackerRank", "hchaudhari1221", "#2EC866", "HR", "Short drills to keep the edge sharp.", None),
]  # set the last field to e.g. ("250", "problems solved") once you want a real number on a tile


def arena(fname, platform, handle, accent, badge, line, stat):
    W, H = 440, 140
    stat_svg = ""
    if stat:
        stat_svg = (f'<text x="{W - 30}" y="116" text-anchor="end" font-family="{SERIF}" font-weight="700" font-size="34" fill="{PARCH}">{esc(stat[0])}</text>'
                    f'<text x="{W - 30}" y="132" text-anchor="end" font-family="{SANS}" font-size="11" fill="{FOG}">{esc(stat[1])}</text>')
    body = f"""
<clipPath id="c"><rect width="{W}" height="{H}" rx="16"/></clipPath>
{panel(W, H, 16)}
<g clip-path="url(#c)"><rect width="7" height="{H}" fill="{accent}"/></g>
<text x="30" y="54" font-family="{SERIF}" font-weight="700" font-size="26" fill="{PARCH}">{esc(platform)}</text>
<text x="30" y="80" font-family="{MONO}" font-size="13" fill="{FOG}">@{esc(handle)}</text>
<text x="30" y="116" font-family="{SERIF}" font-style="italic" font-size="15" fill="{AMBER}">{esc(line)}</text>
<circle cx="{W - 56}" cy="52" r="26" fill="none" stroke="{accent}" stroke-width="2"/>
<circle cx="{W - 56}" cy="52" r="26" fill="none" stroke="{accent}" stroke-opacity=".6"><animate attributeName="r" values="26;38" dur="3.4s" repeatCount="indefinite"/><animate attributeName="stroke-opacity" values=".6;0" dur="3.4s" repeatCount="indefinite"/></circle>
<text x="{W - 56}" y="57" text-anchor="middle" font-family="{SANS}" font-weight="700" font-size="14" fill="{accent}">{esc(badge)}</text>
{stat_svg}
"""
    save(f"arena-{fname}.svg", svg(W, H, f"{platform} profile: {handle}", f"{platform} handle {handle}. {line}", body))


# ------------------------------------------------------- character sheet ---
def check(x, y, color):
    return (f'<circle cx="{x}" cy="{y}" r="8" fill="{color}" fill-opacity=".18" stroke="{color}"/>'
            f'<path d="M{x - 3.5} {y} l2.5 3 l5 -6" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')


def sheet():
    W, H = 1000, 430
    inv = ["Next.js, React and React Native", "Node.js, Express, Spring Boot, Django", "PostgreSQL, MongoDB, MySQL, Prisma",
           "Socket.IO, WebRTC, Stream SDK", "Gemini API, RAG, Ollama", "AWS, Docker, Vercel"]
    quests = [("done", "Hacktoberfest 2023 and 2024"), ("done", "LoomCV, Coditor and ConverseCloud shipped"),
              ("done", "LaTeX Report Studio, built in 14 phases"), ("active", "Heartwave, in progress"),
              ("active", "Pomowl, in progress"), ("active", ".NET, learning")]
    effects = ["caffeinated", "anime-distracted", "2 a.m. refactor urge", "headphones on, busy", "debugs like a detective"]

    def head(x, t):
        return (f'<text x="{x}" y="148" font-family="{SERIF}" font-style="italic" font-size="21" fill="{AMBER}">{t}</text>'
                f'<line x1="{x}" y1="158" x2="{x + 56}" y2="158" stroke="{AMBER}" stroke-opacity=".6" stroke-width="2"/>')

    inv_svg = "".join(f'<text x="40" y="{190 + i * 32}" font-family="{SANS}" font-size="15" fill="{PARCH}">{esc(t)}</text>' for i, t in enumerate(inv))
    q_svg = ""
    for i, (st, t) in enumerate(quests):
        y = 190 + i * 32
        if st == "done":
            q_svg += check(348, y - 5, LAGOON)
        else:
            q_svg += (f'<circle cx="348" cy="{y - 5}" r="8" fill="none" stroke="{BUOY}" stroke-dasharray="3 3"/>')
        q_svg += f'<text x="368" y="{y}" font-family="{SANS}" font-size="15" fill="{PARCH}">{esc(t)}</text>'
    ef_svg, x, y = "", 730, 172
    for t in effects:
        w = len(t) * 7.6 + 24
        if x + w > 962:
            x, y = 730, y + 36
        ef_svg += (f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="27" rx="13.5" fill="{PARCH}" fill-opacity=".07" stroke="{PARCH}" stroke-opacity=".2"/>'
                   f'<text x="{x + w / 2:.0f}" y="{y + 18}" text-anchor="middle" font-family="{SANS}" font-size="13" fill="{PARCH}">{esc(t)}</text>')
        x += w + 8
    body = f"""
<clipPath id="c"><rect width="{W}" height="{H}" rx="20"/></clipPath>
{panel(W, H, 20)}
<g clip-path="url(#c)">{stars(W, 110, 22, 5)}</g>
<text x="40" y="64" font-family="{SERIF}" font-weight="700" font-size="36" fill="{PARCH}">Heramb Chaudhari</text>
<text x="40" y="94" font-family="{SERIF}" font-style="italic" font-size="18" fill="{FOG}">Level 4 explorer, full-stack class. Guild: ACM Student Chapter, RCPIT (Treasurer).</text>
{compass(900, 72, 44, 90, label=False)}
<line x1="30" y1="116" x2="{W - 30}" y2="116" stroke="{AMBER}" stroke-opacity=".25" stroke-dasharray="2 6"/>
{head(40, "Inventory")}{inv_svg}
{head(340, "Quests")}{q_svg}
{head(730, "Status effects")}{ef_svg}
<text x="40" y="408" font-family="{SERIF}" font-style="italic" font-size="17" fill="{FOG}">Alignment: chaotic productive. Weakness: “just one more”, in both anime and debugging.</text>
"""
    save("character-sheet.svg", svg(W, H, "Explorer character sheet", "A playful character sheet: inventory of tools, completed and active quests, and status effects.", body))


# ---------------------------------------------------------------- footer ---
def footer():
    W, H = 1280, 280
    back = "0,280 0,205 140,170 260,200 420,160 560,195 700,165 860,205 1000,150 1130,190 1280,160 1280,280"
    front = "0,280 0,240 180,205 330,232 520,190 700,230 900,198 1100,234 1280,208 1280,280"
    body = f"""
<clipPath id="c"><rect width="{W}" height="{H}" rx="22"/></clipPath>
{panel(W, H)}
<g clip-path="url(#c)">
{stars(W, 150, 60, 21)}
<g opacity="0"><line x1="0" y1="0" x2="-70" y2="-28" stroke="{PARCH}" stroke-width="2" stroke-linecap="round"/>
<animateTransform attributeName="transform" type="translate" from="260 40" to="900 200" dur="8s" repeatCount="indefinite"/>
<animate attributeName="opacity" values="0;1;0;0" keyTimes="0;.08;.25;1" dur="8s" repeatCount="indefinite"/></g>
<polygon points="{back}" fill="#10304a"/>
<polygon points="{front}" fill="{INK2}"/>
<line x1="1000" y1="150" x2="1000" y2="116" stroke="{AMBER}" stroke-width="2"/>
<polygon points="1000,116 1030,124 1000,132" fill="{BUOY}"><animate attributeName="points" dur="2.4s" repeatCount="indefinite"
 values="1000,116 1030,124 1000,132;1000,116 1027,120 1000,132;1000,116 1030,124 1000,132"/></polygon>
</g>
<text x="640" y="88" text-anchor="middle" font-family="{SERIF}" font-weight="700" font-size="38" fill="{PARCH}">Thanks for dropping by the atlas.</text>
<text x="640" y="128" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="20" fill="{FOG}">Every pin on this map started as “just one more commit.”</text>
"""
    save("footer.svg", svg(W, H, "Footer", "Mountains under a night sky with a flag on the highest peak. Thanks for dropping by the atlas.", body))


if __name__ == "__main__":
    banner()
    divider()
    for c in CARDS:
        card(*c)
    passport()
    log()
    for a in ARENA:
        arena(*a)
    sheet()
    footer()
