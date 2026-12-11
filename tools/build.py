#!/usr/bin/env python3
"""
Deep-sea profile for github.com/Izumx.

Every card is a "dive": the further down the README you scroll, the deeper
the water gets (darker, fewer light rays, more bioluminescence), ending on
the seabed in the footer.

Run:  python tools/build.py   ->  writes assets/*-dark.svg and *-light.svg
Only CSS + SMIL animations are used, so everything plays inside GitHub's <img>.
"""
import math
import os
import random
import re
from xml.sax.saxutils import escape as esc

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "..", "assets")
ICON_DIR = os.path.join(ROOT, "icons")  # simple-icons (CC0), 24x24 paths

W = 880
SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, Inter, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'JetBrains Mono', 'Cascadia Code', Menlo, Consolas, monospace"
MAX_DEPTH = 4000.0

# --------------------------------------------------------------------------- palette

PAL = {
    "dark": dict(
        top0="#0F3445", top1="#061A24",      # water colour at the surface (top, bottom of card)
        abyss0="#040B11", abyss1="#010306",  # water colour at the seabed
        ink="#EAFBF8", muted="#8FB0B8", dim="#5A7C86",
        g1="#7CF3DC", g2="#B4A5FF",           # bioluminescence: teal + violet
        dot="#C8FFF4", dotop=1.0,
        ray="#A8F7EA", rayop=0.13,
        border="#7CF3DC", borderop=0.18,
        node="#0B2230", nodeop=0.92,
        bubble="#BFF8EE",
        floor="#01070B", floor2="#021019",
    ),
    "light": dict(
        top0="#F4FCFC", top1="#D3EDF1",
        abyss0="#DCEFF2", abyss1="#AFD5DD",
        ink="#0A2A33", muted="#43656E", dim="#78969E",
        g1="#0B9C87", g2="#6753D9",
        dot="#0E5E6B", dotop=0.5,
        ray="#FFFFFF", rayop=0.65,
        border="#0A2A33", borderop=0.13,
        node="#FFFFFF", nodeop=0.78,
        bubble="#0E6F7C",
        floor="#8DBFC9", floor2="#A6CFD7",
    ),
}


def mix(a, b, t):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(a, b))


def depth_t(depth):
    """0 at the surface, 1 at the seabed (log-ish so the first metres matter most)."""
    return min(1.0, math.log1p(depth / 40) / math.log1p(MAX_DEPTH / 40))


# --------------------------------------------------------------------------- icons

def icon_path(name):
    with open(os.path.join(ICON_DIR, name + ".svg"), encoding="utf-8") as f:
        return re.search(r' d="([^"]+)"', f.read()).group(1)


# LinkedIn was removed from simple-icons, so a plain "in" mark is drawn instead.
LINKEDIN = ("M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9.75h3.96V21H3zM9.5 9.75h3.8v1.54h.05"
            "c.53-1 1.82-2.05 3.75-2.05 4 0 4.75 2.64 4.75 6.07V21h-3.96v-5.06c0-1.2-.02-2.76-1.68-2.76"
            "-1.69 0-1.94 1.32-1.94 2.67V21H9.5z")


# --------------------------------------------------------------------------- card scaffold

class Card:
    def __init__(self, name, h, depth, title, theme, seed, radius=20):
        self.name, self.h, self.depth, self.title = name, h, depth, title
        self.theme, self.p = theme, PAL[theme]
        self.t = depth_t(depth)
        self.rng = random.Random(seed)
        self.radius = radius
        self.css, self.defs, self.body, self.front = [], [], [], []
        self._base()

    # ---- building blocks -------------------------------------------------

    def _base(self):
        p, t, h = self.p, self.t, self.h
        bg0 = mix(p["top0"], p["abyss0"], t)
        bg1 = mix(p["top1"], p["abyss1"], t)
        self.defs.append(
            f'<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{bg0}"/>'
            f'<stop offset="1" stop-color="{bg1}"/></linearGradient>'
            f'<clipPath id="card"><rect width="{W}" height="{h}" rx="{self.radius}"/></clipPath>'
            f'<radialGradient id="glow1"><stop offset="0" stop-color="{p["g1"]}" stop-opacity="0.32"/>'
            f'<stop offset="1" stop-color="{p["g1"]}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="glow2"><stop offset="0" stop-color="{p["g2"]}" stop-opacity="0.32"/>'
            f'<stop offset="1" stop-color="{p["g2"]}" stop-opacity="0"/></radialGradient>'
        )
        self.css.append(
            "@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }"
            ".sway { animation: sway 9s ease-in-out infinite alternate; }"
            "@keyframes sway { from { transform: translateX(-7px); } to { transform: translateX(7px); } }"
            ".tw { animation: tw 5s ease-in-out infinite; }"
            "@keyframes tw { 0%, 100% { opacity: 0.1; } 50% { opacity: 1; } }"
            ".ping { animation: ping 3.2s cubic-bezier(.2,.6,.3,1) infinite; }"
            "@keyframes ping { from { transform: scale(1); opacity: 0.7; } to { transform: scale(2.1); opacity: 0; } }"
            ".breathe { animation: breathe 6s ease-in-out infinite; }"
            "@keyframes breathe { 0%, 100% { opacity: 0.45; } 50% { opacity: 1; } }"
            ".nudge { animation: nudge 2.4s ease-in-out infinite; }"
            "@keyframes nudge { 0%, 100% { transform: translateX(0); } 50% { transform: translateX(4px); } }"
            ".pulse { animation: pulse 3.6s ease-in-out infinite; }"
            "@keyframes pulse { 0%, 100% { transform: scale(1, 1); } 35% { transform: scale(1.09, 0.84); } }"
            ".swim { animation: swim 3.6s ease-in-out infinite; }"
            "@keyframes swim { 0%, 100% { transform: translateY(0); } 45% { transform: translateY(-9px); } }"
            ".drift { animation: drift 14s ease-in-out infinite alternate; }"
            "@keyframes drift { from { transform: translate(-10px, 4px); } to { transform: translate(10px, -6px); } }"
            f".bub {{ animation: bub linear infinite; }}"
            f"@keyframes bub {{ 0% {{ transform: translateY(0); opacity: 0; }} 8% {{ opacity: 1; }}"
            f" 80% {{ opacity: 0.85; }} 100% {{ transform: translateY(-{h + 40}px); opacity: 0; }} }}"
            ".wob { animation: wob 2.6s ease-in-out infinite alternate; }"
            "@keyframes wob { from { transform: translateX(-3px); } to { transform: translateX(3px); } }"
        )
        self.body.append(f'<rect width="{W}" height="{h}" fill="url(#bg)"/>')

    def plankton(self, density=1.0):
        """Three parallax layers of particles drifting upward (seamless loop)."""
        p, rng, h = self.p, self.rng, self.h
        # deeper water -> more glowing specks
        layers = [(200, 170, 9, 0.35, 0.6, 110), (300, 250, 6, 0.6, 0.85, 72), (440, 360, 4, 1.0, 1.0, 44)]
        for i, (tw, th, n, r, op, dur) in enumerate(layers):
            n = max(1, round(n * density))
            dots = "".join(
                f'<circle cx="{rng.uniform(0, tw):.1f}" cy="{rng.uniform(0, th):.1f}" '
                f'r="{rng.uniform(r * 0.7, r * 1.5):.2f}" fill="{p["dot"]}" '
                f'opacity="{rng.uniform(op * 0.45, op) * p["dotop"]:.2f}"/>'
                for _ in range(n)
            )
            self.defs.append(f'<pattern id="L{i}" width="{tw}" height="{th}" patternUnits="userSpaceOnUse">{dots}</pattern>')
            self.css.append(
                f".up{i} {{ animation: up{i} {dur * (0.8 + 0.4 * rng.random()):.0f}s linear infinite; }}"
                f"@keyframes up{i} {{ to {{ transform: translateY(-{th * 2}px); }} }}"
            )
            rect = f'<rect x="-40" y="0" width="{W + 80}" height="{h + th * 2 + 10}" fill="url(#L{i})"/>'
            g = f'<g class="up{i}">{rect}</g>'
            if i == 2:
                g = f'<g class="sway">{g}</g>'
            self.body.append(g)

    def twinkles(self, n, x0=0, x1=W, y0=0, y1=None, colors=("g1", "g2", "dot")):
        p, rng = self.p, self.rng
        y1 = self.h if y1 is None else y1
        for _ in range(n):
            c = p[rng.choice(colors)]
            self.body.append(
                f'<circle cx="{rng.uniform(x0, x1):.1f}" cy="{rng.uniform(y0, y1):.1f}" r="{rng.uniform(0.8, 1.7):.1f}" '
                f'fill="{c}" class="tw" style="animation-duration:{rng.uniform(3.5, 8):.1f}s;'
                f'animation-delay:-{rng.uniform(0, 8):.1f}s"/>'
            )

    def rays(self, xs):
        """God rays from the surface; they fade out with depth."""
        p = self.p
        strength = (1 - self.t) ** 1.6
        if strength < 0.05:
            return
        self.defs.append(
            f'<linearGradient id="ray" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{p["ray"]}" stop-opacity="{p["rayop"] * strength:.3f}"/>'
            f'<stop offset="1" stop-color="{p["ray"]}" stop-opacity="0"/></linearGradient>'
        )
        self.css.append(
            ".ray { animation: ray 11s ease-in-out infinite alternate; }"
            "@keyframes ray { from { transform: rotate(-5deg); opacity: 0.45; } to { transform: rotate(5deg); opacity: 1; } }"
        )
        rng = self.rng
        for x in xs:
            w0, w1 = rng.uniform(6, 18), rng.uniform(40, 90)
            ln = self.h * rng.uniform(0.9, 1.25)
            skew = rng.uniform(-50, 30)
            self.body.append(
                f'<g transform="translate({x} -6)"><g class="ray" style="animation-duration:{rng.uniform(8, 15):.1f}s;'
                f'animation-delay:-{rng.uniform(0, 10):.1f}s"><polygon points="{-w0:.1f},0 {w0:.1f},0 {skew + w1:.1f},{ln:.0f} '
                f'{skew - w1:.1f},{ln:.0f}" fill="url(#ray)"/></g></g>'
            )

    def bubbles(self, n, x0, x1, rmin=1.4, rmax=4.2):
        p, rng = self.p, self.rng
        for _ in range(n):
            r = rng.uniform(rmin, rmax)
            dur = rng.uniform(9, 18) * (self.h / 380) ** 0.5
            self.body.append(
                f'<g transform="translate({rng.uniform(x0, x1):.1f} {self.h + 12})"><g class="bub" '
                f'style="animation-duration:{dur:.1f}s;animation-delay:-{rng.uniform(0, dur):.1f}s">'
                f'<g class="wob" style="animation-duration:{rng.uniform(1.8, 3.4):.1f}s">'
                f'<circle r="{r:.1f}" fill="{p["bubble"]}" fill-opacity="0.06" stroke="{p["bubble"]}" '
                f'stroke-opacity="0.55" stroke-width="0.9"/>'
                f'<circle cx="{-r * 0.35:.1f}" cy="{-r * 0.35:.1f}" r="{max(0.5, r * 0.25):.1f}" fill="{p["bubble"]}" '
                f'opacity="0.7"/></g></g></g>'
            )

    def jelly(self, x, y, R, color="g1", dur=3.6, delay=0.0, opacity=1.0, tentacles=7):
        """A pulsing, swimming jellyfish with waving tentacles (SMIL on path d)."""
        p, rng = self.p, self.rng
        c = p[color]
        gid = f"bell{color}"
        if not any(f'id="{gid}"' in d for d in self.defs):
            self.defs.append(
                f'<radialGradient id="{gid}" cx="0.5" cy="0.7" r="0.75">'
                f'<stop offset="0" stop-color="{c}" stop-opacity="0.65"/>'
                f'<stop offset="0.65" stop-color="{c}" stop-opacity="0.22"/>'
                f'<stop offset="1" stop-color="{c}" stop-opacity="0.08"/></radialGradient>'
            )
        tparts = []
        for i in range(tentacles):
            tx = -0.72 * R + i * (1.44 * R / (tentacles - 1))
            ln = R * rng.uniform(1.5, 2.5)
            a = R * rng.uniform(0.12, 0.26)
            d1 = f"M{tx:.1f} 1 C{tx + a:.1f} {ln * .33:.1f} {tx - a:.1f} {ln * .66:.1f} {tx + a * .4:.1f} {ln:.1f}"
            d2 = f"M{tx:.1f} 1 C{tx - a:.1f} {ln * .33:.1f} {tx + a:.1f} {ln * .66:.1f} {tx - a * .4:.1f} {ln:.1f}"
            td = rng.uniform(2.8, 4.6)
            tparts.append(
                f'<path d="{d1}" fill="none" stroke="{c}" stroke-opacity="0.5" stroke-width="{max(0.6, R / 45):.2f}" '
                f'stroke-linecap="round"><animate attributeName="d" values="{d1};{d2};{d1}" dur="{td:.1f}s" '
                f'begin="-{rng.uniform(0, td):.1f}s" repeatCount="indefinite"/></path>'
            )
        for s in (-1, 1):  # oral arms
            ox, ln = s * R * 0.14, R * 1.5
            d1 = f"M{ox:.1f} 0 C{ox + R * .25:.1f} {ln * .3:.1f} {ox - R * .25:.1f} {ln * .65:.1f} {ox + s * R * .1:.1f} {ln:.1f}"
            d2 = f"M{ox:.1f} 0 C{ox - R * .25:.1f} {ln * .3:.1f} {ox + R * .25:.1f} {ln * .65:.1f} {ox - s * R * .1:.1f} {ln:.1f}"
            tparts.append(
                f'<path d="{d1}" fill="none" stroke="{c}" stroke-opacity="0.32" stroke-width="{max(1.4, R / 12):.1f}" '
                f'stroke-linecap="round"><animate attributeName="d" values="{d1};{d2};{d1}" dur="5.2s" '
                f'begin="-{rng.uniform(0, 5):.1f}s" repeatCount="indefinite"/></path>'
            )
        bell = (f"M{-R} 0 C{-R} {-1.25 * R:.1f} {R} {-1.25 * R:.1f} {R} 0 "
                f"Q{.75 * R:.1f} {.16 * R:.1f} {.5 * R:.1f} 0 Q{.25 * R:.1f} {.16 * R:.1f} 0 0 "
                f"Q{-.25 * R:.1f} {.16 * R:.1f} {-.5 * R:.1f} 0 Q{-.75 * R:.1f} {.16 * R:.1f} {-R} 0Z")
        inner = (
            f'<path d="M{-.6 * R:.1f} {-.12 * R:.1f} Q0 {-.85 * R:.1f} {.6 * R:.1f} {-.12 * R:.1f}" fill="none" '
            f'stroke="{c}" stroke-opacity="0.35" stroke-width="{max(0.6, R / 50):.2f}"/>'
            + "".join(
                f'<ellipse cx="{s * .27 * R:.1f}" cy="{-.38 * R:.1f}" rx="{.15 * R:.1f}" ry="{.09 * R:.1f}" fill="none" '
                f'stroke="{c}" stroke-opacity="0.45" stroke-width="{max(0.6, R / 50):.2f}"/>' for s in (-1, 1))
        )
        anim = f'style="animation-duration:{dur}s;animation-delay:-{delay}s"'
        self.body.append(
            f'<g transform="translate({x} {y})" opacity="{opacity}">'
            f'<g class="drift" style="animation-duration:{rng.uniform(11, 18):.0f}s;animation-delay:-{rng.uniform(0, 9):.1f}s">'
            f'<g class="swim" {anim}>'
            f'<ellipse cx="0" cy="{-.3 * R:.1f}" rx="{2.1 * R:.1f}" ry="{1.9 * R:.1f}" fill="url(#glow{1 if color == "g1" else 2})" class="breathe" {anim}/>'
            f'{"".join(tparts)}'
            f'<g class="pulse" {anim}><path d="{bell}" fill="url(#{gid})" stroke="{c}" stroke-opacity="0.75" '
            f'stroke-width="{max(0.8, R / 40):.2f}"/>{inner}'
            f'<path d="M{-.55 * R:.1f} {-.62 * R:.1f} Q{-.25 * R:.1f} {-.95 * R:.1f} {.15 * R:.1f} {-.92 * R:.1f}" fill="none" '
            f'stroke="#FFFFFF" stroke-opacity="0.35" stroke-width="{max(0.8, R / 30):.1f}" stroke-linecap="round"/></g>'
            f'</g></g></g>'
        )

    def fish_school(self, y, n=7, scale=1.0, dur=60, delay=0, color="dim", opacity=0.55, direction=-1):
        p, rng = self.p, self.rng
        fish = []
        for _ in range(n):
            fx, fy, s = rng.uniform(0, 70), rng.uniform(-14, 14), rng.uniform(0.7, 1.2) * scale
            fish.append(
                f'<g transform="translate({fx:.1f} {fy:.1f}) scale({s:.2f})"><g class="wob" '
                f'style="animation-duration:{rng.uniform(1.2, 2.2):.1f}s">'
                f'<path d="M0 0 C3 -3.2 9 -3.2 12 0 C9 3.2 3 3.2 0 0Z M11 0 L16 -3.2 L15 0 L16 3.2Z" '
                f'fill="{p[color]}"/></g></g>'
            )
        start, end = (W + 40, -140) if direction < 0 else (-140, W + 40)
        flip = "" if direction < 0 else ' transform="scale(-1 1)"'
        self.css.append(
            f".school{len(self.css)} {{ animation: school{len(self.css)} {dur}s linear infinite; animation-delay: -{delay}s; }}"
            f"@keyframes school{len(self.css)} {{ from {{ transform: translate({start}px, {y}px); }}"
            f" to {{ transform: translate({end}px, {y - 18}px); }} }}"
        )
        cls = f"school{len(self.css) - 1}"
        self.body.append(f'<g class="{cls}" opacity="{opacity}"><g{flip}>{"".join(fish)}</g></g>')

    def depth_label(self, x=None, y=26, anchor="end"):
        x = W - 28 if x is None else x
        d = f"−{int(self.depth):04d} m" if self.depth else "0000 m · surface"
        self.front.append(
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{MONO}" font-size="11" '
            f'fill="{self.p["dim"]}" letter-spacing="1">{d}</text>'
        )

    def chevron(self, x, y):
        self.front.append(
            f'<g transform="translate({x} {y})"><g class="nudge"><path d="M-4 -8l8 8-8 8" fill="none" '
            f'stroke="{self.p["muted"]}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></g></g>'
        )

    def icon_disc(self, x, y, r, inner, ping=True, color="g1"):
        p = self.p
        rings = ""
        if ping:
            rings = "".join(
                f'<circle r="{r}" fill="none" stroke="{p[color]}" stroke-opacity="0.6" class="ping" '
                f'style="animation-delay:-{d}s"/>' for d in (0, 1.6))
        self.front.append(
            f'<g transform="translate({x} {y})">{rings}<circle r="{r}" fill="{p["node"]}" fill-opacity="{p["nodeop"]}" '
            f'stroke="{p[color]}" stroke-opacity="0.45"/>{inner}</g>'
        )

    def text(self, x, y, s, size, fill, family=SANS, weight=400, anchor="start", extra=""):
        self.front.append(
            f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{extra}>{esc(s)}</text>'
        )

    # ---- output ------------------------------------------------------------

    def save(self):
        p, h = self.p, self.h
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">\n'
            f'<title>{esc(self.title)}</title>\n<style>{"".join(self.css)}</style>\n'
            f'<defs>{"".join(self.defs)}</defs>\n'
            f'<g clip-path="url(#card)">\n' + "\n".join(self.body) + "\n" + "\n".join(self.front) + "\n</g>\n"
            f'<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="{self.radius}" fill="none" '
            f'stroke="{p["border"]}" stroke-opacity="{p["borderop"]}"/>\n</svg>\n'
        )
        path = os.path.join(OUT, f"{self.name}-{self.theme}.svg")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(svg)
        return path, len(svg.encode())


# --------------------------------------------------------------------------- cards

def hero(theme):
    c = Card("hero", 380, 0, "Eskendir (Izumx): AI/ML engineer from Kazakhstan. LLM fine-tuning, applied ML and EdTech. "
             "Open to remote AI/ML internships.", theme, seed=7)
    p = c.p
    # surface shimmer
    c.css.append(".surf { animation: surf 7s linear infinite; } @keyframes surf { to { transform: translateX(-120px); } }"
                 ".surf2 { animation: surf 11s linear infinite reverse; }"
                 ".blink { animation: blink 1.1s steps(1) infinite; } @keyframes blink { 50% { fill-opacity: 0; } }"
                 ".bob { animation: bob 2.2s ease-in-out infinite; } @keyframes bob { 50% { transform: translateY(5px); } }")
    wave = "M-120 8 " + " ".join(f"Q{x + 30} {2 if i % 2 == 0 else 14} {x + 60} 8" for i, x in enumerate(range(-120, W + 240, 60)))
    c.body.append(f'<g class="surf"><path d="{wave}" fill="none" stroke="{p["ray"]}" stroke-opacity="0.35" stroke-width="1.2"/></g>')
    c.body.append(f'<g class="surf2" transform="translate(0 7)"><path d="{wave}" fill="none" stroke="{p["g1"]}" stroke-opacity="0.18"/></g>')
    c.rays([430, 505, 590, 660, 745, 820, 140, 300])
    c.body.append(f'<ellipse cx="680" cy="190" rx="260" ry="150" fill="url(#glow2)" class="drift" style="animation-duration:20s"/>')
    c.plankton(1.0)
    c.fish_school(300, n=8, scale=1.0, dur=70, delay=20, opacity=0.5)
    c.fish_school(120, n=5, scale=0.7, dur=95, delay=70, opacity=0.35, direction=1)
    c.bubbles(16, 440, 860)
    c.bubbles(5, 30, 420, 1.0, 2.6)
    c.jelly(470, 108, 11, "g1", dur=3.1, delay=1.2, opacity=0.8, tentacles=5)
    c.jelly(820, 288, 17, "g2", dur=4.0, delay=0.6, opacity=0.85, tentacles=5)
    c.jelly(575, 248, 25, "g2", dur=3.4, delay=2.0, opacity=0.95, tentacles=6)
    c.jelly(700, 165, 58, "g1", dur=3.8, delay=0.0, opacity=1.0, tentacles=9)
    c.twinkles(14, 420, 870)
    # text block
    c.text(56, 96, "~/izumx  ·  ai/ml engineer", 13, p["g1"], MONO, extra=' letter-spacing="0.5"')
    c.text(54, 152, "Eskendir", 52, p["ink"], weight=600, extra=' letter-spacing="-1"')
    c.text(56, 190, "LLM fine-tuning · applied ML · EdTech", 19, p["muted"])
    c.text(56, 218, "Kazakhstan · building useful AI", 19, p["muted"])
    # status pill
    c.front.append(
        f'<g transform="translate(56 248)"><rect width="300" height="34" rx="17" fill="{p["node"]}" '
        f'fill-opacity="{p["nodeop"] * 0.8:.2f}" stroke="{p["g1"]}" stroke-opacity="0.35"/>'
        f'<g transform="translate(18 17)"><circle r="4" fill="{p["g1"]}"/><circle r="4" fill="none" stroke="{p["g1"]}" class="ping"/></g>'
        f'<text x="32" y="22" font-family="{MONO}" font-size="13" fill="{p["ink"]}">open to remote AI/ML internships'
        f'<tspan fill="{p["g1"]}" class="blink">▍</tspan></text></g>'
    )
    c.front.append(
        f'<g transform="translate(56 330)"><g transform="translate(5 -4)"><g class="bob"><path d="M-5 -3l5 5 5-5" fill="none" '
        f'stroke="{p["dim"]}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></g></g>'
        f'<text x="18" font-family="{MONO}" font-size="11" fill="{p["dim"]}" letter-spacing="1.5">SCROLL TO DIVE</text></g>'
    )
    c.depth_label()
    return c


def stats(theme):
    c = Card("stats", 150, 60, "9B models fine-tuned with QLoRA. 1000+ Hugging Face downloads last month. "
             "3rd place at WorldSkills Kazakhstan 2026. 100+ participants in the ReadX Marathon.", theme, seed=11)
    p = c.p
    c.rays([120, 330, 560, 760])
    c.plankton(0.8)
    c.bubbles(6, 20, 860, 1, 2.6)
    items = [("9B", "fine-tuned with QLoRA", "g1"), ("1000+", "HF downloads / month", "g2"),
             ("3rd", "WorldSkills KZ 2026", "g1"), ("100+", "ReadX Marathon readers", "g2")]
    for i, (num, label, col) in enumerate(items):
        cx = 110 + i * 220
        c.body.append(f'<ellipse cx="{cx}" cy="72" rx="90" ry="46" fill="url(#glow{1 if col == "g1" else 2})" '
                      f'class="breathe" style="animation-delay:-{i * 1.5}s"/>')
        if i:
            c.front.append(f'<line x1="{cx - 110}" y1="40" x2="{cx - 110}" y2="112" stroke="{p["border"]}" stroke-opacity="{p["borderop"]}"/>')
        c.text(cx, 82, num, 38, p["ink"], weight=600, anchor="middle", extra=' letter-spacing="-0.5"')
        c.text(cx, 110, label, 12, p["muted"], MONO, anchor="middle")
        c.front.append(f'<circle cx="{cx}" cy="34" r="2.4" fill="{p[col]}" class="tw" style="animation-delay:-{i}s"/>')
    c.depth_label(y=22)
    return c


def glyph(kind, p):
    g1, g2 = p["g1"], p["g2"]
    if kind == "nn":
        nodes = {"a": [(-14, -10), (-14, 10)], "b": [(0, -14), (0, 0), (0, 14)], "c": [(14, -7), (14, 7)]}
        lines = []
        for l1, l2 in (("a", "b"), ("b", "c")):
            for x1, y1 in nodes[l1]:
                for x2, y2 in nodes[l2]:
                    lines.append(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{g1}" stroke-opacity="0.35"/>'
                                 f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{g1}" class="flow"/>')
        dots = "".join(f'<circle cx="{x}" cy="{y}" r="3" fill="{g2 if k == "b" else g1}"/>' for k, v in nodes.items() for x, y in v)
        return f'<g fill="none" stroke-width="1">{"".join(lines)}</g>{dots}'
    if kind == "shield":
        return (f'<path d="M0 -17 L13 -11 V0 C13 9 7 14 0 17 C-7 14 -13 9 -13 0 V-11Z" fill="{g1}" fill-opacity="0.1" '
                f'stroke="{g1}" stroke-width="1.6" stroke-linejoin="round"/>'
                f'<path d="M-6 0 L-1.5 5 L7 -5" fill="none" stroke="{g2}" stroke-width="2.2" stroke-linecap="round" '
                f'stroke-linejoin="round" class="draw"/>')
    if kind == "book":
        return (f'<path d="M0 -10 C-5 -14 -12 -14 -17 -12 V12 C-12 10 -5 10 0 14Z" fill="{g1}" fill-opacity="0.1" stroke="{g1}" '
                f'stroke-width="1.5" stroke-linejoin="round"/>'
                f'<path d="M0 -10 C5 -14 12 -14 17 -12 V12 C12 10 5 10 0 14Z" fill="{g2}" fill-opacity="0.1" stroke="{g2}" '
                f'stroke-width="1.5" stroke-linejoin="round"/>'
                f'<g class="page"><path d="M0 -10 C4 -13 9 -13.5 13 -12.5 V10 C9 9.5 4 10 0 13Z" fill="{g2}" fill-opacity="0.25" '
                f'stroke="{g2}" stroke-width="1"/></g>'
                + "".join(f'<path d="M-13 {y} H-4" stroke="{g1}" stroke-opacity="0.6" stroke-width="1"/>' for y in (-5, 0, 5)))
    if kind == "leaf":
        return (f'<path d="M-11 11 C-13 -5 -2 -13 12 -12 C13 2 5 13 -11 11Z" fill="{g1}" fill-opacity="0.15" stroke="{g1}" '
                f'stroke-width="1.5" stroke-linejoin="round"/>'
                f'<path d="M-11 11 L7 -7 M-4 4 H3 M-1 1 V-6" fill="none" stroke="{g1}" stroke-width="1.1" stroke-linecap="round"/>'
                f'<path id="sat" d="M-22 0 A22 9 0 1 1 22 0 A22 9 0 1 1 -22 0Z" fill="none" stroke="{g2}" stroke-opacity="0.6" '
                f'stroke-dasharray="2 3" transform="rotate(-20)"/>'
                f'<g transform="rotate(-20)"><rect x="-4.5" y="-2.5" width="9" height="5" rx="1.2" fill="{g2}">'
                f'<animateMotion dur="7s" repeatCount="indefinite" rotate="auto"><mpath href="#sat"/></animateMotion></rect></g>')
    if kind == "terminal":  # an agent typing tool calls into a shell
        return (f'<rect x="-18" y="-14" width="36" height="28" rx="4" fill="{g1}" fill-opacity="0.08" stroke="{g1}" '
                f'stroke-width="1.4"/><path d="M-18 -8 H18" stroke="{g1}" stroke-opacity="0.5"/>'
                + "".join(f'<circle cx="{x}" cy="-11" r="1.1" fill="{g2}"/>' for x in (-14, -10.5, -7))
                + f'<path d="M-13 -3 L-9 0.5 L-13 4" fill="none" stroke="{g2}" stroke-width="1.6" stroke-linecap="round" '
                f'stroke-linejoin="round"/>'
                f'<g transform="translate(-6 0.5)"><rect y="-1" width="17" height="2" rx="1" fill="{g1}" class="type"/></g>'
                f'<rect x="-6" y="7" width="5" height="2" rx="1" fill="{g1}" class="cur"/>')
    raise ValueError(kind)


PROJECTS = [
    ("cipher", "Cipher-9B", "Agentic 9B cybersecurity model: 11% → 78% on long-horizon agent tasks",
     "QLoRA · SFT → RFT → DPO · tool calling · GGUF", "terminal", 150),
    ("izumxai", "IzumxAI", "Local LLMs: QLoRA fine-tunes of Qwen, distilled 27B → 9B, GGUF releases",
     "PyTorch · PEFT · llama.cpp · Ollama · Hugging Face", "nn", 300),
    ("tazatender", "TazaTender", "Explainable risk scoring for public-procurement audits",
     "CatBoost · SHAP · MLflow · DVC · FastAPI", "shield", 450),
    ("ielts", "IELTS NewsSync", "Bilingual IELTS reading with AI tutoring, quizzes and spaced repetition",
     "Next.js · TypeScript · Supabase · LLM APIs", "book", 600),
    ("zherkoz", "ZherKoz", "Satellite land monitoring for Zhambyl region, NDVI from Sentinel-2",
     "FastAPI · PostgreSQL · React · aiogram", "leaf", 800),
]


def project(theme, idx):
    slug, title, desc, tags, kind, depth = PROJECTS[idx]
    c = Card(f"project-{slug}", 132, depth, f"{title}: {desc}. Built with {tags.replace(' · ', ', ')}. Open repository.",
             theme, seed=100 + idx, radius=18)
    p = c.p
    c.css.append(".flow { stroke-dasharray: 3 9; animation: flow 1.6s linear infinite; }"
                 "@keyframes flow { to { stroke-dashoffset: -12; } }"
                 ".draw { stroke-dasharray: 22; animation: draw 3.5s ease-in-out infinite; }"
                 "@keyframes draw { 0% { stroke-dashoffset: 22; } 40%, 80% { stroke-dashoffset: 0; } 100% { stroke-dashoffset: -22; } }"
                 ".page { animation: page 4s ease-in-out infinite; }"
                 "@keyframes page { 0%, 30% { transform: scaleX(1); } 50%, 80% { transform: scaleX(-1); } 100% { transform: scaleX(1); } }"
                 ".type { animation: type 3s steps(6) infinite; }"
                 "@keyframes type { 0% { transform: scaleX(0); } 70%, 100% { transform: scaleX(1); } }"
                 ".cur { animation: cur 1s steps(1) infinite; } @keyframes cur { 50% { opacity: 0; } }")
    c.rays([650, 760] if idx < 2 else [])
    c.plankton(0.9)
    c.twinkles(4 + idx * 3, 560, 870)
    c.bubbles(5, 700, 860, 1, 2.8)
    c.jelly(772, 70, 13 + idx, "g2" if idx % 2 else "g1", dur=3.2 + idx * 0.3, delay=idx, opacity=0.55, tentacles=5)
    c.icon_disc(78, 66, 34, glyph(kind, p), color="g2" if idx % 2 else "g1")
    c.text(138, 52, title, 22, p["ink"], weight=600)
    c.text(138, 80, desc, 15, p["muted"])
    c.text(138, 108, tags, 12, p["g1"], MONO)
    c.chevron(840, 66)
    c.depth_label(y=24)
    return c


STACK = [("python", "Python"), ("pytorch", "PyTorch"), ("huggingface", "HuggingFace"), ("mlflow", "MLflow"),
         ("dvc", "DVC"), ("docker", "Docker"), ("postgresql", "Postgres"), ("fastapi", "FastAPI"),
         ("nextdotjs", "Next.js"), ("typescript", "TypeScript"), ("supabase", "Supabase"), ("react", "React")]


def stack(theme):
    c = Card("stack", 250, 1000, "Tech stack: " + ", ".join(n for _, n in STACK) + ".", theme, seed=21)
    p = c.p
    c.css.append(".flow { fill: none; stroke-dasharray: 2 14; animation: flow 6s linear infinite; }"
                 "@keyframes flow { to { stroke-dashoffset: -160; } }"
                 ".bob { animation: bob 8s ease-in-out infinite alternate; }"
                 "@keyframes bob { from { transform: translateY(-3px); } to { transform: translateY(3px); } }")
    c.plankton(1.1)
    c.twinkles(22)
    c.bubbles(8, 20, 860, 1, 2.4)
    c.fish_school(205, n=6, scale=0.8, dur=80, delay=10, opacity=0.35, color="g2")
    c.text(56, 34, "AI/ML  ·  MLOps & data  ·  product", 11, p["dim"], MONO, extra=' letter-spacing="1.5"')
    c.depth_label(y=34)
    n = len(STACK)
    xs = [62 + i * (W - 124) / (n - 1) for i in range(n)]
    ys = [92 if i % 2 == 0 else 166 for i in range(n)]
    rng = c.rng
    links = []
    for i in range(n - 1):
        d = f"M{xs[i]:.1f} {ys[i]} L{xs[i + 1]:.1f} {ys[i + 1]}"
        col = p["g1"] if i < 5 else p["g2"]
        links.append(f'<path d="{d}" stroke="{col}" stroke-opacity="0.18"/>'
                     f'<path d="{d}" class="flow" stroke="{col}" stroke-opacity="0.8" stroke-width="1.6" '
                     f'stroke-linecap="round" style="animation-delay:-{rng.uniform(0, 6):.1f}s"/>')
    c.front.append(f'<g fill="none">{"".join(links)}</g>')
    for i, (slug, label) in enumerate(STACK):
        col = "g1" if i < 6 else "g2"
        ic = (f'<g transform="translate(-12 -12)"><path d="{icon_path(slug)}" fill="{p["ink"]}" fill-opacity="0.92"/></g>')
        c.front.append(
            f'<g transform="translate({xs[i]:.1f} {ys[i]})"><g class="bob" style="animation-duration:{rng.uniform(6, 10):.1f}s;'
            f'animation-delay:-{rng.uniform(0, 8):.1f}s">'
            f'<circle r="44" fill="url(#glow{1 if col == "g1" else 2})" class="breathe" style="animation-delay:-{i * 0.7:.1f}s"/>'
            f'<circle r="27" fill="{p["node"]}" fill-opacity="{p["nodeop"]}" stroke="{p[col]}" stroke-opacity="0.5"/>{ic}'
            f'<text y="46" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{p["muted"]}">{label}</text></g></g>'
        )
    return c


CONTACTS = [
    ("telegram", "Telegram", "@IzumxJr", 2000),
    ("linkedin", "LinkedIn", "Yeskendir Bakhitzhanov", 2400),
    ("huggingface", "Hugging Face", "huggingface.co/Izumx", 2800),
]


def contact(theme, idx):
    slug, label, value, depth = CONTACTS[idx]
    c = Card(slug, 96, depth, f"{label}: {value}", theme, seed=300 + idx, radius=16)
    p = c.p
    c.plankton(0.8)
    c.twinkles(16, 300, 870)
    c.jelly(680, 52, 10, "g2" if idx % 2 == 0 else "g1", dur=3.3, delay=idx, opacity=0.6, tentacles=5)
    d = LINKEDIN if slug == "linkedin" else icon_path(slug)
    c.icon_disc(56, 48, 24, f'<g transform="translate(-11 -11) scale(0.917)"><path d="{d}" fill="{p["ink"]}"/></g>',
                color="g1" if idx % 2 == 0 else "g2")
    c.text(100, 40, label, 15, p["muted"])
    c.text(100, 70, value, 22, p["ink"], MONO, weight=500)
    c.chevron(840, 48)
    c.depth_label(x=812, y=52)
    return c


def footer(theme):
    c = Card("footer", 130, 4000, "Seabed. From an idea to something people can use.", theme, seed=41, radius=16)
    p = c.p
    c.css.append(".kelp { animation: kelp 6s ease-in-out infinite alternate; }"
                 "@keyframes kelp { from { transform: rotate(-6deg); } to { transform: rotate(6deg); } }"
                 ".lure { animation: lure 3s ease-in-out infinite; }"
                 "@keyframes lure { 0%, 100% { opacity: 0.55; transform: translateY(0); } 50% { opacity: 1; transform: translateY(-3px); } }")
    c.plankton(0.6)
    c.twinkles(26, 0, W, 0, 90)
    c.fish_school(60, n=4, scale=0.9, dur=55, delay=5, opacity=0.4, color="g2", direction=1)
    rng = c.rng
    # kelp
    for x in [40, 62, 118, 640, 668, 700, 790, 826, 848]:
        hgt = rng.uniform(40, 80)
        col = p["g1"] if rng.random() < 0.6 else p["g2"]
        leaves = "".join(
            f'<ellipse cx="{(3 if k % 2 else -3)}" cy="{-hgt * (k + 1) / 5:.1f}" rx="2.6" ry="6" fill="{col}" fill-opacity="0.25" '
            f'transform="rotate({25 if k % 2 else -25} {(3 if k % 2 else -3)} {-hgt * (k + 1) / 5:.1f})"/>' for k in range(4))
        c.body.append(
            f'<g transform="translate({x} 122)"><g class="kelp" style="animation-duration:{rng.uniform(4, 8):.1f}s;'
            f'animation-delay:-{rng.uniform(0, 6):.1f}s"><path d="M0 0 C-6 {-hgt * .3:.0f} 6 {-hgt * .6:.0f} 0 {-hgt:.0f}" '
            f'fill="none" stroke="{col}" stroke-opacity="0.55" stroke-width="2" stroke-linecap="round"/>{leaves}</g></g>'
        )
    # seabed dunes
    c.body.append(f'<path d="M0 112 C120 96 220 118 360 106 S600 92 720 108 S840 100 880 104 V130 H0Z" fill="{p["floor2"]}"/>')
    c.body.append(f'<path d="M0 120 C150 110 260 126 420 116 S700 108 880 118 V130 H0Z" fill="{p["floor"]}"/>')
    # anglerfish lure glowing on a stalk near a rock
    c.body.append(
        f'<path d="M520 124 C520 104 540 96 560 100 C574 103 584 112 590 124Z" fill="{p["floor"]}"/>'
        f'<path d="M548 100 C546 84 556 74 568 76" fill="none" stroke="{p["dim"]}" stroke-width="1.3"/>'
        f'<g class="lure"><circle cx="569" cy="76" r="18" fill="url(#glow1)"/>'
        f'<circle cx="569" cy="76" r="3.2" fill="{p["g1"]}"/></g>'
    )
    c.text(W / 2, 50, "from an idea to something people can use", 14, p["muted"], MONO, anchor="middle")
    c.depth_label(x=W / 2, y=74, anchor="middle")
    return c


# --------------------------------------------------------------------------- section icons (24x24)

def small_icon(name, theme, inner, css):
    p = PAL[theme]
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">'
           f'<style>@media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}{css}</style>'
           f'{inner(p)}</svg>\n')
    with open(os.path.join(OUT, f"icon-{name}-{theme}.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)


ICONS = {
    "jelly": (
        lambda p: (f'<g transform="translate(12 11)"><g class="p"><path d="M-8 0C-8 -10 8 -10 8 0Q6 1.5 4 0Q2 1.5 0 0Q-2 1.5 -4 0'
                   f'Q-6 1.5 -8 0Z" fill="{p["g1"]}" fill-opacity="0.25" stroke="{p["g1"]}" stroke-width="1.4" '
                   f'stroke-linejoin="round"/></g>'
                   + "".join(f'<path d="M{x} 1.5c1.5 3 -1.5 5 0 9" fill="none" stroke="{p["g2"]}" stroke-width="1.2" '
                             f'stroke-linecap="round" class="t" style="animation-delay:-{i * .4}s"/>' for i, x in enumerate((-4, 0, 4)))
                   + '</g>'),
        ".p { animation: p 3s ease-in-out infinite; } @keyframes p { 35% { transform: scale(1.1, .85); } }"
        ".t { animation: t 3s ease-in-out infinite; } @keyframes t { 50% { transform: translateY(-1px) skewX(8deg); } }",
    ),
    "bubbles": (
        lambda p: "".join(
            f'<g transform="translate({x} 22)"><circle r="{r}" fill="none" stroke="{p["g1"] if i % 2 == 0 else p["g2"]}" '
            f'stroke-width="1.4" class="b" style="animation-delay:-{i * 1.1}s"/></g>' for i, (x, r) in enumerate(((7, 3), (15, 4.5), (11, 2.2)))),
        ".b { animation: b 3.3s ease-in infinite; } @keyframes b { 0% { transform: translateY(0); opacity: 0; } 15% { opacity: 1; }"
        " 100% { transform: translateY(-18px); opacity: 0; } }",
    ),
    "pearl": (
        lambda p: (f'<path d="M2 15 C2 8 22 8 22 15 C18 21 6 21 2 15Z" fill="{p["g2"]}" fill-opacity="0.2" stroke="{p["g2"]}" '
                   f'stroke-width="1.4" stroke-linejoin="round"/><path d="M2 15 C4 5 20 5 22 15" fill="none" stroke="{p["g2"]}" '
                   f'stroke-width="1.4" class="lid"/><circle cx="12" cy="14" r="3.2" fill="{p["g1"]}" class="g"/>'
                   f'<circle cx="11" cy="13" r="1" fill="#FFFFFF" opacity="0.8"/>'),
        ".g { animation: g 2.6s ease-in-out infinite; } @keyframes g { 50% { opacity: .45; } }"
        ".lid { animation: lid 5s ease-in-out infinite; transform-origin: 2px 15px; }"
        " @keyframes lid { 0%, 60%, 100% { transform: rotate(0); } 75% { transform: rotate(-12deg); } }",
    ),
    "sonar": (
        lambda p: (f'<g transform="translate(12 12)">'
                   + "".join(f'<circle r="3" fill="none" stroke="{p["g1"]}" stroke-width="1.3" class="r" '
                             f'style="animation-delay:-{d}s"/>' for d in (0, 1, 2))
                   + f'<circle r="2.6" fill="{p["g2"]}"/></g>'),
        ".r { animation: r 3s ease-out infinite; } @keyframes r { from { transform: scale(1); opacity: 1; } to { transform: scale(3.3); opacity: 0; } }",
    ),
    "wave": (
        lambda p: (f'<defs><clipPath id="c"><rect width="24" height="24" rx="5"/></clipPath></defs><g clip-path="url(#c)">'
                   f'<g class="w"><path d="M-12 14 q3 -4 6 0 t6 0 t6 0 t6 0 t6 0 t6 0 t6 0" fill="none" stroke="{p["g1"]}" '
                   f'stroke-width="1.6" stroke-linecap="round"/></g>'
                   f'<g class="w2"><path d="M-12 19 q3 -3 6 0 t6 0 t6 0 t6 0 t6 0 t6 0 t6 0" fill="none" stroke="{p["g2"]}" '
                   f'stroke-width="1.3" stroke-linecap="round" opacity="0.8"/></g>'
                   f'<rect x="5" y="4" width="2.4" height="6" rx="1" fill="{p["g1"]}"/><rect x="10.8" y="2" width="2.4" height="8" rx="1" '
                   f'fill="{p["g2"]}"/><rect x="16.6" y="5" width="2.4" height="5" rx="1" fill="{p["g1"]}"/></g>'),
        ".w { animation: w 2.4s linear infinite; } .w2 { animation: w 3.6s linear infinite; }"
        " @keyframes w { to { transform: translateX(12px); } }",
    ),
}


def main():
    os.makedirs(OUT, exist_ok=True)
    total = 0
    for theme in PAL:
        cards = [hero(theme), stats(theme), stack(theme), footer(theme)]
        cards += [project(theme, i) for i in range(len(PROJECTS))]
        cards += [contact(theme, i) for i in range(len(CONTACTS))]
        for card in cards:
            path, size = card.save()
            total += size
            print(f"{os.path.basename(path):34s} {size / 1024:6.1f} KB")
        for name, (inner, css) in ICONS.items():
            small_icon(name, theme, inner, css)
    print(f"total {total / 1024:.0f} KB")


if __name__ == "__main__":
    main()
