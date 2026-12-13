#!/usr/bin/env python3
"""make-banner.py: a repository's banner, as one small SVG with no dependencies. Part of README-STANDARD.md.

    python3 scripts/make-banner.py --title NAME --subtitle "WHAT IT IS" --family amber --motif waves \\
                                   [--kicker "WHOSE IT IS"] [--count N] [--seed TEXT] [--out assets/banner.svg]
    python3 scripts/make-banner.py --palette 134e4a,0f766e,0d9488,ccfbf1 ...   # your own four shades, instead of --family
    python3 scripts/make-banner.py --style seed --title NAME --subtitle ...     # a house style: waves or seed (brass unless told)
    python3 scripts/make-banner.py --again 180 ...                             # the opening plays again by itself every 3 minutes
    python3 scripts/make-banner.py --again 180 --from banner.svg --out b.svg   # make a banner this script drew play again
    python3 scripts/make-banner.py --list                                      # families, styles and motifs
    python3 scripts/make-banner.py --check assets/banner.svg ...               # does a banner meet the standard?
    python3 scripts/make-banner.py --check-readme README.md ...                # does a README meet the standard?
    python3 scripts/make-banner.py --icons README.md [--family amber]          # copy the icons it names, toned (Lucide; Phosphor for maroon)

The same words give the same picture, and different words give a different one: the geometry grows from --seed, which
defaults to the title. Choose the motif for what the repository means; left out, it is picked from the title.
A banner may say only its name: --subtitle "" (written out on purpose, so a forgotten subtitle is still refused).

Two house styles, for when the picture should say "the lab made this" before it says anything else (--style):
  * waves, for a front door: a sun held by an open circle, waves drawing in beneath it.
  * seed, for a beginning: thin threads leave one point and find each other. First drawn by hand for a repository
    that was a seed and not a spec (Nov 2026), then kept here so the next beginning can wear it.
A style sets the motif and, unless --family or --palette says otherwise, the lab's brass on slate.

The maroon family (drasticstatic's own repositories, Nov 5, 2026; short names drasticstatic and ds) is the one family that
names its ground: dark navy, 1a1a2e into 0f3460, with a maroon ember behind the picture. Every other family keeps the ground
it has always mixed from its deep shade, so regenerating any banner made before maroon comes out byte for byte the same.

What the fleet's hand-drawn banners taught, kept here so nobody relearns it:
  * Motion lives only inside @media (prefers-reduced-motion: no-preference). Outside it every element is in its
    finished state, so a reader who asked for less, or a viewer that ignores CSS, sees the whole picture at once.
    SMIL (<animate>) cannot honour that setting, so it is never used.
  * An opaque ground, so one file reads the same on GitHub's light and dark themes.
  * The words hold still. Only the picture moves.
  * Cost: no filters and no blur; an intro that finishes, then at most two quiet loops at 12 frames a second (steps()).
    An SVG in an <img> repaints on the main thread, and a banner should not warm anyone's laptop.
  * Playing again (--again): a README allows no script and no button, so the opening repeats by CSS alone, every few
    minutes with a long, still rest between, each mark winding back just before its turn. It lives inside the same
    reduced-motion block, so a reader who asked for less sees the finished picture and nothing repeats.
  * System fonts only: an SVG in an <img> cannot load anything, so no font files, no images, no links, no script.
    That is also why a banner from this script passes the public-lane tripwire.
"""
import argparse
import colorsys
import hashlib
import math
import random
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape

W, H, RAIL = 1200, 260, 12
TEXT_X, TEXT_W = 56, 590
ZONE = (668, 28, 1160, 222)  # x0, y0, x1, y1: where the picture lives
FONT = "Helvetica Neue, Helvetica, Arial, sans-serif"

# One family per organisation, four shades each: proposals-template/TONES.md is the register.
FAMILIES = {
    "amber": ("6b4f1d", "b45309", "d97706", "fef3c7"),
    "purple": ("3b1f6e", "7c3aed", "5b2bb5", "ede9fe"),
    "teal": ("134e4a", "0f766e", "0d9488", "ccfbf1"),
    "blue": ("1e3a8a", "1d4ed8", "2563eb", "dbeafe"),
    "emerald": ("064e3b", "047857", "059669", "d1fae5"),
    "magenta": ("9d174d", "be185d", "ec4899", "fce7f3"),
    "brass": ("334155", "8a6a2a", "d9a441", "f1f5f9"),
    "rainbow": ("312e81", "7c3aed", "2563eb", "f5f3ff"),
    "maroon": ("1a1a2e", "5c1a2b", "800020", "fbeef1"),
}
RAINBOW = ("dc2626", "ea580c", "ca8a04", "16a34a", "2563eb", "7c3aed")
ALIASES = {"thef": "amber", "pir": "purple", "psanctuary": "teal", "ethereal-offering": "teal", "church": "blue",
           "org": "emerald", "taylor": "magenta", "lab": "brass", "david": "rainbow", "drasticstatic": "maroon", "ds": "maroon"}
# The icon stroke for GitHub's light and dark pages. Purple's primary is too dark on the dark page, so it uses its mid.
ICON_STROKE = {"amber": "d97706", "purple": "7c3aed", "teal": "0d9488", "blue": "2563eb", "emerald": "059669",
               "magenta": "ec4899", "brass": "d9a441", "rainbow": "7c4dff", "maroon": "800020"}
# A family that names its own ground instead of mixing one from its deep shade: (ground_a, ground_b, ember colours).
# The ember is one radial gradient under the picture, so the hue is the family's while the ground stays dark navy.
GROUNDS = {"maroon": ("1a1a2e", "0f3460", ("800020", "5c1a2b"))}


# ---------------------------------------------------------------- colour
def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    """t = 0 gives a, t = 1 gives b."""
    return "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(rgb(a), rgb(b)))


def luminance(h):
    def channel(c):
        c /= 255
        return c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4
    r, g, b = map(channel, rgb(h))
    return .2126 * r + .7152 * g + .0722 * b


def contrast(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + .05) / (lo + .05)


def legible(colour, on, least):
    """The colour, moved toward white only as far as it takes to reach the contrast asked for on this ground."""
    for t in range(0, 101, 2):
        c = mix(colour, "ffffff", t / 100)
        if contrast(c, on) >= least:
            return c
    return "ffffff"


class Tone:
    def __init__(self, shades, hues=None, ground=None):
        self.deep, self.mid, self.primary, self.tint = shades
        self.hues = hues
        self.ground_a = ground[0] if ground else mix(self.deep, "0a0f1a", .62)
        self.ground_b = ground[1] if ground else mix(self.deep, "0a0f1a", .86)
        worst = self.ground_a if luminance(self.ground_a) > luminance(self.ground_b) else self.ground_b
        self.title = legible(self.tint, worst, 7)
        self.sub = legible(mix(self.tint, self.ground_a, .14), worst, 4.5)
        self.line = legible(self.primary, worst, 3.2)
        self.kicker = legible(self.primary, worst, 4.5)
        self.hi = mix(self.line, self.tint, .55)
        self.dim = mix(self.line, self.ground_a, .55)
        self.faint = mix(self.line, self.ground_a, .8)
        self.pit = mix(self.ground_a, "0a0f1a", .5) if ground else self.ground_b
        # Empty for every family without a named ground, which is what keeps their banners byte-identical.
        self.ember_defs = self.ember_rect = ""
        if ground:
            hot, warm = ground[2]
            self.ember_defs = (f'\n    <radialGradient id="ember" gradientUnits="userSpaceOnUse" cx="962" cy="124" r="390"><stop offset="0" stop-color="#{hot}" stop-opacity=".8"/>'
                               f'<stop offset=".6" stop-color="#{warm}" stop-opacity=".45"/><stop offset="1" stop-color="#{warm}" stop-opacity="0"/></radialGradient>')
            self.ember_rect = f'\n    <rect width="{W}" height="{H}" fill="url(#ember)"/>'


# ---------------------------------------------------------------- words
def est_width(s, size, bold=False):
    """Roughly how wide Helvetica sets this. There is no font to measure in an <img>, so it errs a little wide."""
    w = 0
    for c in s:
        if c in "iljI.,:;'|!·": w += .30
        elif c in " -_ftr()": w += .36
        elif c in "mwMW": w += .88
        elif c.isupper() or c.isdigit(): w += .70 if c.isupper() else .58
        else: w += .57
    return w * size * (1.05 if bold else 1)


def wrap(text, size, width, bold=False, breaks=r"(?<=\s)|(?<=[-_/])"):
    """Greedy wrap. A long repository name may break after - _ or /, and a word never breaks in the middle."""
    lines, cur = [], ""
    for tok in [t for t in re.split(breaks, text) if t]:
        if cur and est_width((cur + tok).rstrip(), size, bold) > width:
            lines.append(cur.rstrip())
            cur = tok
        else:
            cur += tok
    if cur.strip():
        lines.append(cur.rstrip())
    return lines


def fit_title(title):
    for lines_allowed, sizes in ((1, range(60, 37, -2)), (2, range(46, 27, -2))):
        for size in sizes:
            lines = wrap(title, size, TEXT_W, bold=True)
            if len(lines) <= lines_allowed and all(est_width(x, size, True) <= TEXT_W for x in lines):
                return size, lines
    sys.exit(f"make-banner: the title is too long to set in two lines, even at 28px: {title!r}. Shorten it.")


def fit_subtitle(subtitle):
    for size in (23, 21, 19):
        lines = wrap(subtitle, size, TEXT_W, breaks=r"(?<=\s)")
        if len(lines) <= 3 and all(est_width(x, size) <= TEXT_W for x in lines):
            return size, lines
    sys.exit(f"make-banner: the subtitle needs more than three lines: {subtitle!r}. Say it in fewer words; the TL;DR "
             "below the banner can carry the rest.")


# ---------------------------------------------------------------- motifs (each returns its marks and its sentence for <desc>)
def delay(s):
    return f' style="animation-delay:{s:.2f}s"'


def line_path(d, stroke, width, cls="draw", start=0.3, extra=""):
    return (f'<path class="{cls}" pathLength="100" d="{d}" fill="none" stroke="{stroke}" stroke-width="{width}" '
            f'stroke-linecap="round" stroke-linejoin="round"{delay(start)}{extra}/>')


def halo(x, y, r, colour):
    return f'<circle class="halo" cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="none" stroke="{colour}" stroke-width="2"/>'


def m_path(t, rng, n):
    n = n or 6
    x0, y0, x1, y1 = ZONE
    pts = []
    for i in range(n):
        f = i / (n - 1)
        wobble = (rng.random() - .3) * 34 if 0 < i < n - 1 else 0
        pts.append((x0 + 24 + f * (x1 - x0 - 48), y1 - 24 - f * (y1 - y0 - 52) + wobble))
    out = [f'<g stroke="{t.faint}" stroke-width="1" opacity=".5">']
    out += [f'<path d="M{x0 + i * (x1 - x0) / 7:.0f} {y0}V{y1}"/>' for i in range(8)]
    out += [f'<path d="M{x0} {y0 + i * (y1 - y0) / 3:.0f}H{x1}"/>' for i in range(4)]
    out.append("</g>")
    out.append(line_path("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts), "url(#line)", 3))
    accent = getattr(t, "accent", None)
    out.append(halo(*pts[-1], 13, accent or t.hi))
    out.append(f'<g font-family="{FONT}" font-size="13" font-weight="700" text-anchor="middle">')
    for i, (x, y) in enumerate(pts):
        out.append(f'<g class="arrive"{delay(.4 + i * 2.8 / (n - 1))}><circle cx="{x:.1f}" cy="{y:.1f}" r="13" fill="{t.pit}" '
                   f'stroke="{accent if accent and i == n - 1 else t.line}" stroke-width="2.5"/><text x="{x:.1f}" y="{y + 4.5:.1f}" fill="{t.hi}">{i + 1}</text></g>')
    out.append("</g>")
    return out, f"{n} numbered stops on a line that climbs, each arriving in turn"


def m_mycelium(t, rng, n):
    n = n or 5
    x0, y0, x1, y1 = ZONE
    hx, hy = x1 - 54, (y0 + y1) / 2 + (rng.random() - .5) * 40
    out, nodes = [], []
    for i in range(n):
        f = (i + .5) / n
        ex = x0 + 20 + rng.random() * 150
        ey = y0 + 14 + f * (y1 - y0 - 28) + (rng.random() - .5) * 12
        c1 = (hx - 70 - rng.random() * 60, hy + (ey - hy) * .55 + (rng.random() - .5) * 30)
        c2 = (ex + 60 + rng.random() * 70, ey + (rng.random() - .5) * 46)
        out.append(line_path(f"M{hx:.1f} {hy:.1f}C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {ex:.1f} {ey:.1f}", "url(#line)", 2.6, start=.2 + i * .3))
        nodes.append((ex, ey, 1.6 + i * .3))
        # a side thread from about the middle of each main thread
        u = .45 + rng.random() * .2
        mx = (1 - u) ** 3 * hx + 3 * (1 - u) ** 2 * u * c1[0] + 3 * (1 - u) * u ** 2 * c2[0] + u ** 3 * ex
        my = (1 - u) ** 3 * hy + 3 * (1 - u) ** 2 * u * c1[1] + 3 * (1 - u) * u ** 2 * c2[1] + u ** 3 * ey
        bx, by = mx - 30 - rng.random() * 40, my + (.5 - rng.random()) * 64
        by = min(max(by, y0 + 8), y1 - 8)
        out.append(line_path(f"M{mx:.1f} {my:.1f}Q{(mx + bx) / 2:.1f} {by:.1f} {bx:.1f} {by:.1f}", t.dim, 1.6, start=1.4 + i * .3))
        nodes.append((bx, by, 2.4 + i * .3))
    for i, (x, y, d) in enumerate(nodes):
        main = i % 2 == 0
        out.append(f'<circle class="arrive"{delay(d)} cx="{x:.1f}" cy="{y:.1f}" r="{6 if main else 3.5}" fill="{t.line if main else t.dim}"/>')
    out.append(halo(hx, hy, 18, t.hi))
    out.append(f'<circle class="breathe" cx="{hx:.1f}" cy="{hy:.1f}" r="15" fill="{t.line}"/>')
    out.append(f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="6" fill="{t.tint}"/>')
    return out, f"threads grow from one node toward {n} others, the way mycelium finds its neighbours"


def m_seed(t, rng, n):
    """The seed style: thin threads leave one point, and on the way out each one finds its neighbour."""
    n = n or 7
    x0, y0, x1, y1 = ZONE
    hx, hy = x1 - 54, (y0 + y1) / 2 + (rng.random() - .5) * 30
    out, ends, mids = [], [], []
    for i in range(n):
        f = (i + .5) / n
        ex = x0 + 16 + rng.random() * 140
        ey = y0 + 12 + f * (y1 - y0 - 24) + (rng.random() - .5) * 10
        c1 = (hx - 80 - rng.random() * 70, hy + (ey - hy) * .5 + (rng.random() - .5) * 26)
        c2 = (ex + 70 + rng.random() * 80, ey + (rng.random() - .5) * 40)
        out.append(line_path(f"M{hx:.1f} {hy:.1f}C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {ex:.1f} {ey:.1f}", "url(#line)", 1.8, start=.2 + i * .25))
        ends.append((ex, ey))
        u = .5 + rng.random() * .15  # where on this thread the next one will be met
        mids.append(((1 - u) ** 3 * hx + 3 * (1 - u) ** 2 * u * c1[0] + 3 * (1 - u) * u ** 2 * c2[0] + u ** 3 * ex,
                     (1 - u) ** 3 * hy + 3 * (1 - u) ** 2 * u * c1[1] + 3 * (1 - u) * u ** 2 * c2[1] + u ** 3 * ey))
    # the finding: each thread reaches from its middle to the next thread's middle, and neighbouring ends join hands
    for i in range(n - 1):
        (ax, ay), (bx, by) = mids[i], mids[i + 1]
        out.append(line_path(f"M{ax:.1f} {ay:.1f}Q{(ax + bx) / 2 - 24:.1f} {(ay + by) / 2:.1f} {bx:.1f} {by:.1f}", t.dim, 1.1, start=1.8 + i * .25))
        (px, py), (qx, qy) = ends[i], ends[i + 1]
        out.append(line_path(f"M{px:.1f} {py:.1f}Q{(px + qx) / 2 - 30:.1f} {(py + qy) / 2:.1f} {qx:.1f} {qy:.1f}", t.dim, 1.0, start=2.4 + i * .25))
    for i, (x, y) in enumerate(ends):
        out.append(f'<circle class="arrive"{delay(1.4 + i * .25)} cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{t.line}"/>')
    for i, (x, y) in enumerate(mids):
        out.append(f'<circle class="arrive"{delay(2.2 + i * .25)} cx="{x:.1f}" cy="{y:.1f}" r="2.5" fill="{t.dim}"/>')
    out.append(halo(hx, hy, 18, t.hi))
    out.append(f'<circle class="breathe" cx="{hx:.1f}" cy="{hy:.1f}" r="14" fill="{t.line}"/>')
    out.append(f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="5.5" fill="{t.tint}"/>')
    return out, f"thin threads leave one point and find each other: {n} reach out, and each one meets its neighbour on the way"


def m_waves(t, rng, n):
    n = n or 4
    x0, y0, x1, y1 = ZONE
    sx, sy = x0 + 220 + rng.random() * 130, y0 + 66 + rng.random() * 12
    gap = rng.random() * 40
    a0, a1 = math.radians(-60 + gap), math.radians(240 + gap)
    r = 66
    out = [f'<circle class="breathe" cx="{sx:.1f}" cy="{sy:.1f}" r="46" fill="url(#line)"/>']
    arc = (f"M{sx + r * math.cos(a0):.1f} {sy + r * math.sin(a0):.1f}"
           f"A{r} {r} 0 1 1 {sx + r * math.cos(a1):.1f} {sy + r * math.sin(a1):.1f}")
    out.append(line_path(arc, t.line, 4, start=.2))
    for i in range(n):
        y = y1 - 58 + i * 58 / max(n - 1, 1)
        a = 10 + rng.random() * 14
        step = 110 + rng.random() * 50
        d = f"M620 {y:.1f}"
        x, s = 620, 1 if rng.random() > .5 else -1
        while x < W + 40:
            d += f"Q{x + step / 2:.1f} {y + s * a:.1f} {x + step:.1f} {y:.1f}"
            x += step
            s = -s
        out.append(line_path(d, "url(#fade)", 3.2 - i * .4, start=.4 + i * .5))
    return out, f"a sun held by an open circle, and {n} waves drawing in beneath it"


def m_polygon(t, rng, n):
    n = n or 8
    x0, y0, x1, y1 = ZONE
    cx, cy = (x0 + x1) / 2 + 40 + rng.random() * 40, (y0 + y1) / 2
    r = 90
    spin = rng.random() * math.tau / n

    def ring(radius, off):
        return [(cx + radius * math.cos(spin + off + i * math.tau / n), cy + radius * math.sin(spin + off + i * math.tau / n)) for i in range(n)]
    outer, inner = ring(r, 0), ring(r * .6, math.pi / n)
    out = [f'<path d="M{" L".join(f"{x:.1f} {y:.1f}" for x, y in inner)}Z" fill="{t.faint}" fill-opacity=".35" stroke="{t.dim}" stroke-width="1.5"/>']
    out += [f'<path d="M{cx:.1f} {cy:.1f}L{x:.1f} {y:.1f}" stroke="{t.faint}" stroke-width="1"/>' for x, y in outer]
    out.append(line_path("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in outer) + "Z", "url(#line)", 3.5))
    out += [f'<circle class="arrive"{delay(.35 + i * 2.9 / n)} cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{t.pit}" stroke="{t.hi}" stroke-width="2.5"/>' for i, (x, y) in enumerate(outer)]
    out.append(halo(cx, cy, 12, t.hi))
    out.append(f'<circle class="breathe" cx="{cx:.1f}" cy="{cy:.1f}" r="10" fill="{t.line}"/>')
    return out, f"a {n}-sided figure draws itself and its corners arrive one by one"


def m_arch(t, rng, n):
    n = n or 13
    if n % 2 == 0:
        n += 1  # a keystone needs a middle
    x0, y0, x1, y1 = ZONE
    cx, cy, r = (x0 + x1) / 2 + 30 + rng.random() * 50, y1 - 2, 142
    per = math.pi / n
    out = [f'<path d="M{cx - r + 22:.1f} {cy}A{r - 22} {r - 22} 0 0 1 {cx + r - 22:.1f} {cy}Z" fill="{t.faint}" fill-opacity=".28"/>']
    key = n // 2
    for i in range(n):
        a0, a1 = math.pi + i * per + .018, math.pi + (i + 1) * per - .018
        d = (f"M{cx + r * math.cos(a0):.1f} {cy + r * math.sin(a0):.1f}A{r} {r} 0 0 1 {cx + r * math.cos(a1):.1f} {cy + r * math.sin(a1):.1f}")
        dist = abs(i - key)
        wait = .3 + (key - dist) * .28
        colour = t.hi if i == key else mix(t.dim, t.line, (key - dist) / key)
        out.append(f'<path class="arrive"{delay(wait)} d="{d}" fill="none" stroke="{colour}" stroke-width="{34 if i == key else 28}"/>')
    kx, ky = cx, cy - r
    out.append(halo(kx, ky, 22, t.hi))
    for _ in range(4):
        mx, my = cx + (rng.random() - .5) * (r * 1.1), cy - 14 - rng.random() * (r * .55)
        out.append(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{1.6 + rng.random() * 1.6:.1f}" fill="{t.hi}" opacity=".7"/>')
    return out, f"an arch of {n} stones lights from both sides inward until the keystone is reached"


def m_candles(t, rng, n):
    n = n or 15
    x0, y0, x1, y1 = ZONE
    v, walk = 0.0, []
    for _ in range(n):
        o = v
        v += (rng.random() - .36) * .9
        walk.append((o, v, max(o, v) + rng.random() * .45, min(o, v) - rng.random() * .45))
    lo, hi = min(c[3] for c in walk), max(c[2] for c in walk)

    def y_of(q):
        return y1 - 10 - (q - lo) / ((hi - lo) or 1) * (y1 - y0 - 20)
    dx = (x1 - x0 - 24) / n
    out, closes = [], []
    for i, (o, c, h, l) in enumerate(walk):
        x = x0 + 12 + dx * (i + .5)
        top, bot = y_of(max(o, c)), y_of(min(o, c))
        up = c >= o
        colour = t.line if up else t.dim
        body = f'fill="{colour}"' if up else f'fill="{t.pit}" stroke="{colour}" stroke-width="1.5"'
        out.append(f'<g class="arrive"{delay(.25 + i * 2.6 / n)}><path d="M{x:.1f} {y_of(h):.1f}V{y_of(l):.1f}" stroke="{colour}" stroke-width="1.5"/>'
                   f'<rect x="{x - dx * .3:.1f}" y="{top:.1f}" width="{dx * .6:.1f}" height="{max(bot - top, 2):.1f}" rx="1" {body}/></g>')
        closes.append((x, y_of(c)))
    out.append(line_path("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in closes), t.hi, 2, start=1.8))
    out.append(halo(*closes[-1], 9, t.hi))
    out.append(f'<circle cx="{closes[-1][0]:.1f}" cy="{closes[-1][1]:.1f}" r="4.5" fill="{t.hi}"/>')
    return out, f"{n} candles arrive left to right with a line along their closes; the shapes are illustration, not data"


def m_constellation(t, rng, n):
    n = n or 10
    x0, y0, x1, y1 = ZONE
    # A large sky (more than thirty stars, for a home with that many repositories): the stars start closer together,
    # keep looking until every one has a place, and arrive over the same few seconds as thirty would. Thirty or fewer
    # take exactly the numbers they always took, so every constellation drawn before comes out byte for byte the same.
    big = n > 30
    apart, tries_allowed = (62 * math.sqrt(30 / n), 20000) if big else (62, 4000)
    star_step, link_step = (6.96 / (n - 1), 6.16 / (n - 2)) if big else (.24, .22)
    pts = []
    tries = 0
    while len(pts) < n and tries < tries_allowed:
        tries += 1
        p = (x0 + 14 + rng.random() * (x1 - x0 - 28), y0 + 12 + rng.random() * (y1 - y0 - 24))
        if all(math.dist(p, q) > apart - tries / 200 for q in pts):
            pts.append(p)
    # a minimum spanning tree: every star reached, and no line crossing the whole sky
    seen, links = {0}, []
    while len(seen) < len(pts):
        a, b = min(((i, j) for i in seen for j in range(len(pts)) if j not in seen), key=lambda ij: math.dist(pts[ij[0]], pts[ij[1]]))
        links.append((a, b))
        seen.add(b)
    out = [line_path(f"M{pts[a][0]:.1f} {pts[a][1]:.1f}L{pts[b][0]:.1f} {pts[b][1]:.1f}", t.dim, 1.6, start=.3 + i * link_step) for i, (a, b) in enumerate(links)]
    for i, (x, y) in enumerate(pts):
        size = 3 + rng.random() * 3.5 if i else 8
        out.append(f'<circle class="arrive"{delay(.15 + i * star_step)} cx="{x:.1f}" cy="{y:.1f}" r="{size:.1f}" fill="{t.hi if i else t.line}"/>')
    out.insert(0, halo(*pts[0], 13, t.hi))
    return out, f"{len(pts)} stars arrive and join into one constellation"


def m_chain(t, rng, n):
    """Linked blocks: each one arrives, then a link closes it onto the one before. Illustration, never a real chain's data."""
    n = n or 5
    x0, y0, x1, y1 = ZONE
    span = x1 - x0 - 24
    size = min(span / (n + .42 * (n - 1)), 74)
    step = (span - size) / (n - 1)
    drift = rng.random() * math.tau
    mid = (y0 + y1) / 2
    room = (y1 - y0 - size) / 2 - 8
    pts = [(x0 + 12 + size / 2 + i * step, mid + math.sin(drift + i * 1.25) * room * .72) for i in range(n)]
    links, blocks = [], []
    for i in range(n - 1):
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        turn = math.degrees(math.atan2(by - ay, bx - ax))
        cx, cy = (ax + bx) / 2, (ay + by) / 2
        lw, lh = max(step - size, 14) * .5 + 12, max(size * .2, 8)
        # two rings, overlapping at the middle of the gap: the picture of one link closing on the next
        links.append(f'<g class="arrive"{delay(.75 + i * 2.5 / n)} transform="rotate({turn:.1f} {cx:.1f} {cy:.1f})" fill="none" stroke-width="2.5">'
                     f'<rect x="{cx - lw + 2:.1f}" y="{cy - lh / 2:.1f}" width="{lw:.1f}" height="{lh:.1f}" rx="{lh / 2:.1f}" stroke="{t.line}"/>'
                     f'<rect x="{cx - 2:.1f}" y="{cy - lh / 2:.1f}" width="{lw:.1f}" height="{lh:.1f}" rx="{lh / 2:.1f}" stroke="{t.hi}"/></g>')
    for i, (x, y) in enumerate(pts):
        top = y - size / 2
        marks = [f'<rect x="{x - size / 2:.1f}" y="{top:.1f}" width="{size:.1f}" height="{size:.1f}" rx="{max(size * .14, 2):.1f}" fill="{t.pit}" stroke="{t.line}" stroke-width="2.5"/>']
        if size >= 26:  # a block big enough to show a header and the lines it holds
            head = size * .26
            marks.append(f'<rect x="{x - size / 2 + 1.25:.1f}" y="{top + 1.25:.1f}" width="{size - 2.5:.1f}" height="{head:.1f}" rx="{max(size * .11, 2):.1f}" fill="{t.primary}"/>')
            for row in range(3):
                wide = (size - 18) * (.55 + rng.random() * .45)
                ly = top + head + (size - head) * (row + 1) / 4
                marks.append(f'<path d="M{x - size / 2 + 9:.1f} {ly:.1f}h{wide:.1f}" stroke="{t.hi if row == 0 else t.dim}" stroke-width="2" stroke-linecap="round"/>')
        blocks.append(f'<g class="arrive"{delay(.3 + i * 2.5 / n)}>{"".join(marks)}</g>')
    out = links + blocks
    out.append(halo(pts[-1][0], pts[-1][1], int(size / 2) + 8, t.hi))
    return out, f"{n} blocks arrive one by one, each linked to the one before; the shapes are illustration, not data"


def m_unbound(t, rng, n):
    """A chain whose middle link has opened: its two ends lift apart and light comes through the gap. For anything about getting free."""
    n = n or 5  # links on each side of the one that broke
    y1 = ZONE[3]
    mid, foot, anchor = 936, y1 - 46, 236  # the middle of the picture, the level of the chain, how far each outer end sits from the middle
    open_x = 46 + rng.random() * 8  # the middle of each broken half, this far from the middle of the picture
    tilt = math.radians(15 + rng.random() * 3)
    reach = (anchor - open_x) / math.cos(tilt)
    close_in = anchor - reach  # how far each half slides inward while the chain is still whole
    tip_y = foot - reach * math.sin(tilt)
    light_x, light_y = mid, tip_y - 6
    pitch = reach / n
    long_, wide = pitch * 1.35, pitch * .74
    weight = max(wide * .2, 2.2)

    def half(s):
        """One side, in its finished place. s is -1 for the left and +1 for the right."""
        ax, tx = mid + s * anchor, mid + s * open_x
        cx, cy = ax - s * reach * .5, foot - reach * math.sin(tilt) * .14  # lies low, then lifts toward the break
        faces, edges = [], []
        for i in range(n + 1):
            u = i / n
            x = (1 - u) ** 2 * ax + 2 * u * (1 - u) * cx + u * u * tx
            y = (1 - u) ** 2 * foot + 2 * u * (1 - u) * cy + u * u * tip_y
            rise = 2 * (1 - u) * (foot - cy) + 2 * u * (cy - tip_y)
            run = 2 * (1 - u) * (ax - cx) + 2 * u * (cx - tx)
            spin = f' transform="rotate({s * math.degrees(math.atan2(rise, abs(run))):.1f} {x:.1f} {y:.1f})"'
            shade = f' opacity="{.34 + .66 * u:.2f}"' if i < n else ""
            if i == n:  # half of the link that broke: a hook, open toward the light
                r = wide / 2
                far = x + s * (long_ * .6 - r)
                faces.append(f'<path d="M{x:.1f} {y - r:.1f}H{far:.1f}A{r:.1f} {r:.1f} 0 0 {1 if s > 0 else 0} {far:.1f} {y + r:.1f}H{x:.1f}" fill="none" stroke="{t.tint}" '
                             f'stroke-width="{weight:.1f}" stroke-linecap="round"{spin}/>')
            elif (n - i) % 2:  # a link seen from its edge, threaded through its neighbours
                d = f"M{x - long_ * .4:.1f} {y:.1f}h{long_ * .8:.1f}"
                edges.append(f'<path d="{d}" stroke="{t.pit}" stroke-width="{weight * 2.1:.1f}" stroke-linecap="round"{spin}{shade}/>'
                             f'<path d="{d}" stroke="{t.line}" stroke-width="{weight:.1f}" stroke-linecap="round"{spin}{shade}/>')
            else:  # a link seen from its face
                faces.append(f'<rect x="{x - long_ / 2:.1f}" y="{y - wide / 2:.1f}" width="{long_:.1f}" height="{wide:.1f}" rx="{wide / 2:.1f}" fill="none" stroke="{t.hi}" '
                             f'stroke-width="{weight:.1f}"{spin}{shade}/>')
        return "".join(faces + edges), ax

    left, lx = half(-1)
    right, rx = half(1)
    bent = math.degrees(tilt)
    # The chain starts whole and level, and the only thing that ever moves it is this: it opens once, and stays open.
    out = [f"""<style>
    @media (prefers-reduced-motion: no-preference) {{
      .part-l {{ transform-box: view-box; transform-origin: {lx:.1f}px {foot:.1f}px; animation: part-l 2.8s cubic-bezier(.3,.7,.2,1) 1s both; }}
      .part-r {{ transform-box: view-box; transform-origin: {rx:.1f}px {foot:.1f}px; animation: part-r 2.8s cubic-bezier(.3,.7,.2,1) 1s both; }}
    }}
    @keyframes part-l {{ from {{ transform: translate({close_in:.1f}px, 0) rotate({bent:.1f}deg) }} to {{ transform: none }} }}
    @keyframes part-r {{ from {{ transform: translate({-close_in:.1f}px, 0) rotate({-bent:.1f}deg) }} to {{ transform: none }} }}
  </style>""",
           f'<defs><radialGradient id="light" gradientUnits="userSpaceOnUse" cx="{light_x:.1f}" cy="{light_y:.1f}" r="132">'
           f'<stop offset="0" stop-color="#{t.tint}" stop-opacity=".95"/><stop offset=".2" stop-color="#{t.tint}" stop-opacity=".5"/>'
           f'<stop offset=".55" stop-color="#{t.hi}" stop-opacity=".14"/><stop offset="1" stop-color="#{t.hi}" stop-opacity="0"/></radialGradient>'
           f'<radialGradient id="ray" gradientUnits="userSpaceOnUse" cx="{light_x:.1f}" cy="{light_y:.1f}" r="172">'
           f'<stop offset="0" stop-color="#{t.tint}" stop-opacity=".85"/><stop offset="1" stop-color="#{t.tint}" stop-opacity="0"/></radialGradient></defs>',
           f'<g class="arrive"{delay(1.5)}><circle class="breathe" cx="{light_x:.1f}" cy="{light_y:.1f}" r="132" fill="url(#light)"/></g>']
    up = [-90 + k * 14 for k in range(-4, 5)]
    down = [90 + k * 20 for k in range(-2, 3)]
    for i, a in enumerate(sorted(up + down, key=lambda v: abs(v + 90))):
        lift = a < 0
        length = (150 if lift else 92) + rng.random() * 22 - (abs(a + 90) if lift else abs(a - 90)) * .5
        c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
        d = f"M{light_x + c * 20:.1f} {light_y + sn * 20:.1f}L{light_x + c * length:.1f} {light_y + sn * length:.1f}"
        out.append(line_path(d, "url(#ray)", 2.2 if lift else 1.6, start=1.7 + i * .07))
    out.append(f'<g class="arrive"><g class="part-l">{left}</g></g>')
    out.append(f'<g class="arrive"><g class="part-r">{right}</g></g>')
    out.append(halo(light_x, light_y, 26, t.tint))
    return out, "a chain whose middle link has opened; its two ends lift apart and light comes through the gap"


# What a seal may say: drawn around (0, 0) in about 30 by 30. A proposals repository chooses the one that is its own.
GLYPHS = {"check": "M-9 1L-3 8L10 -8",
          "leaf": "M0 13V-7M0 -2C-2 -10 -9 -12 -11 -10C-10 -3 -5 -1 0 -2M0 -6C2 -14 9 -16 11 -14C10 -7 5 -5 0 -6",
          "heart": "M0 12C-15 2 -13 -9 -6.5 -9.5C-3.5 -9.5 -1 -7.5 0 -5C1 -7.5 3.5 -9.5 6.5 -9.5C13 -9 15 2 0 12Z",
          "octagon": "M-5.4 -13H5.4L13 -5.4V5.4L5.4 13H-5.4L-13 5.4V-5.4Z",
          "sprout": "M0 13V-1M0 -1C0 -7 -5 -11 -12 -11C-12 -5 -7 -1 0 -1M0 4C0 -2 5 -6 12 -6C12 -1 7 4 0 4",
          "steeple": "M-12 12H12M-8 12V0M8 12V0M-10.5 0L0 -10L10.5 0ZM0 -10V-15.5M-2.6 -13H2.6M-2.6 12V5H2.6V12",
          "grass": "M-11 12C-10.5 4 -8.5 -2 -5 -6M-3.5 12C-3.5 2 -1.5 -6 2.5 -11.5M4 12C4 6 6 0 10.5 -3.5",
          "wrap": "M-11 7C-13 -7 8 -13 11 -3C14 7 -1 12 -3 4C-4 -2 5 -4 5 1",
          "feather": "M11 -13C-2 -13 -8 -4 -8 5L-11 13M-8 5C1 5 9 -2 11 -13M-6 0H2.5M-3.5 -5H6.5"}


def m_proposal(t, rng, n):
    """Numbered pages settle on a desk, each taller than the last, a thread climbing over their tops; a seal is pressed on the front page.
    For a proposals repository: the shape says "ideas on their way to a decision", --labels the real numbers, --glyph whose seal it is."""
    labels = getattr(t, "labels", None)
    n = len(labels) if labels else (n or 6)
    labels = labels or [f"{i:03d}" for i in range(n)]
    seal = getattr(t, "accent", None) or t.line
    wax = legible(seal, t.pit, 2.2)
    mark = mix(seal, "ffffff", .88)
    x0, y0, x1, y1 = ZONE
    desk = y1 - 18
    fx, fw, ftop = x1 - 158, 118, y0 + 18  # the front page
    room = fx - (x0 + 14)
    back = n - 1
    pw = min(70, room * 1.45 / back) if back else 0
    step = min((room - pw * .45) / back, 84) if back else 0  # a few pages stay close to the front one, not stranded at the far end of the desk
    pages, stops, thread = [], [], []
    for i in range(back):
        f = (i + 1) / back if back < 4 else i / (back - 1)
        x, top = fx - pw * .55 - (back - i) * step + (step - pw * .45 if back > 5 else 0), desk - (72 + f * 62 + (rng.random() - .5) * 8)
        h = desk - top
        fill = mix(t.faint, t.tint, .08 + f * .5)
        ink = legible(t.pit, fill, 4.5) if contrast(t.pit, fill) >= 4.5 else legible(t.tint, fill, 4.5)
        tilt = (rng.random() - .5) * 5
        fold = max(pw * .22, 6)
        body = [f'<path d="M{x:.1f} {top:.1f}H{x + pw - fold:.1f}L{x + pw:.1f} {top + fold:.1f}V{desk:.1f}H{x:.1f}Z" fill="{fill}" stroke="{t.pit}" stroke-width="1.6"/>',
                f'<path d="M{x + pw - fold:.1f} {top:.1f}V{top + fold:.1f}H{x + pw:.1f}" fill="none" stroke="{t.pit}" stroke-width="1.2" opacity=".6"/>']
        if pw >= 34:
            body.append(f'<text x="{x + 8:.1f}" y="{top + 20:.1f}" fill="{ink}" font-family="{FONT}" font-size="14" font-weight="700">{escape(labels[i])}</text>')
            for row in range(int((h - 40) // 13)):
                wide = (pw - 16) * (.55 + rng.random() * .45)
                body.append(f'<path d="M{x + 8:.1f} {top + 34 + row * 13:.1f}h{wide:.1f}" stroke="{ink}" stroke-width="2.4" stroke-linecap="round" opacity=".5"/>')
        cx = x + pw / 2
        pages.append(f'<g class="arrive"{delay(.45 + i * 2.2 / max(back, 1))} transform="rotate({tilt:.1f} {cx:.1f} {desk:.1f})">{"".join(body)}</g>')
        thread.append((cx, top - 12))
        stops.append(f'<circle class="arrive"{delay(.45 + i * 2.2 / max(back, 1))} cx="{cx:.1f}" cy="{top - 12:.1f}" r="4.5" fill="{t.hi}"/>')
    # the front page: light paper, its number, its lines
    front_ink = t.pit if contrast(t.pit, t.tint) >= 4.5 else t.deep
    fold = 18
    fcx = fx + fw / 2
    front = [f'<path d="M{fx:.1f} {ftop:.1f}H{fx + fw - fold:.1f}L{fx + fw:.1f} {ftop + fold:.1f}V{desk:.1f}H{fx:.1f}Z" fill="{t.tint}" stroke="{t.pit}" stroke-width="2"/>',
             f'<path d="M{fx + fw - fold:.1f} {ftop:.1f}V{ftop + fold:.1f}H{fx + fw:.1f}" fill="none" stroke="{t.mid}" stroke-width="1.6"/>',
             f'<text x="{fx + 13:.1f}" y="{ftop + 27:.1f}" fill="{front_ink}" font-family="{FONT}" font-size="19" font-weight="700">{escape(labels[-1])}</text>']
    for row in range(6):
        wide = (fw - 30) * (.5 + rng.random() * .5) if row < 3 else (fw - 74) * (.6 + rng.random() * .4)
        front.append(f'<path d="M{fx + 13:.1f} {ftop + 46 + row * 15:.1f}h{wide:.1f}" stroke="{t.mid}" stroke-width="3" stroke-linecap="round" opacity=".55"/>')
    thread.append((fcx, ftop - 8))
    stamp_at = 2.9
    sx, sy, sr = fx + fw - 6, desk - 32, 31
    bumps = 18 + int(rng.random() * 5)
    rim = [(sx + (sr + (2.2 if k % 2 else -.6) + rng.random() * .7) * math.cos(k * math.tau / (2 * bumps)),
            sy + (sr + (2.2 if k % 2 else -.6) + rng.random() * .7) * math.sin(k * math.tau / (2 * bumps))) for k in range(2 * bumps)]
    wax_edge = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in rim) + "Z"
    out = [f"""<style>
    @media (prefers-reduced-motion: no-preference) {{
      .press {{ transform-box: fill-box; transform-origin: center; animation: press .6s cubic-bezier(.2,1.2,.4,1) {stamp_at:.2f}s both; }}
    }}
    @keyframes press {{ from {{ opacity: 0; transform: scale(1.9) rotate(-14deg) }} to {{ opacity: 1; transform: none }} }}
  </style>""",
           f'<rect x="{x0 + 2}" y="{desk}" width="{x1 - x0 - 4}" height="{y1 - desk + 2}" rx="3" fill="{t.faint}" fill-opacity=".28"/>',
           line_path(f"M{x0 + 2} {desk} H{x1 - 2}", "url(#line)", 3.5, start=.1)]
    out += pages
    if back:
        out.append(line_path("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in thread), "url(#line)", 2.6, start=.4))
    out += stops
    out.append(f'<g class="arrive"{delay(.45 + back * 2.2 / max(back, 1))}>{"".join(front)}</g>')
    if back:
        out.append(f'<circle class="arrive"{delay(.45 + back * 2.2 / max(back, 1))} cx="{fcx:.1f}" cy="{ftop - 8:.1f}" r="5.5" fill="{t.tint}"/>')
    out.append(halo(sx, sy, sr + 4, mix(seal, "ffffff", .55)))
    out.append(f'<g class="press"><path d="M{sx - 13:.1f} {sy + 24:.1f}L{sx - 21:.1f} {sy + 44:.1f}M{sx + 13:.1f} {sy + 24:.1f}L{sx + 21:.1f} {sy + 44:.1f}" fill="none" stroke="{wax}" stroke-width="8" stroke-linecap="round"/>'
               f'<g class="breathe"><path d="{wax_edge}" fill="{wax}" stroke="{t.pit}" stroke-width="1.5"/>'
               f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr - 7}" fill="none" stroke="{mark}" stroke-width="1.8" opacity=".8"/>'
               f'<path transform="translate({sx:.1f} {sy:.1f})" d="{GLYPHS[getattr(t, "glyph", None) or "check"]}" fill="none" stroke="{mark}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></g></g>')
    return out, f"{n} numbered pages settle on a desk, each taller than the last, a thread climbing over them, and a seal is pressed on the front page"


# ---------------------------------------------------------------- scenes
# A scene is a motif that is a small place and not a diagram: a house, a contact sheet, a road, a prism, a lawn, a compass
# at work. Each carries its own motion in its own <style>, inside the same reduced-motion block, and --count is still one
# mark for each thing counted (a room, a frame, a lamp, a feather, a stripe, a circle). Things that turn do so about the
# origin of a group that has been moved into place, so no scene needs a transform-origin. --light gives a scene its one
# small light of another colour.
def scene_style(inside, frames):
    return ("<style>\n    @media (prefers-reduced-motion: no-preference) {\n      " + "\n      ".join(inside) + "\n    }\n    "
            + "\n    ".join(frames) + "\n  </style>")


def m_house(t, rng, n):
    """A floor plan drawn in chalk: a room and a door for each thing counted, three fires, and a pilot light at the front door."""
    n = n or 7
    x0, y0, x1, y1 = ZONE
    px0, py0, px1, py1 = x0 + 4, y0 + 2, x1 - 2, y1 - 16  # the plan; the pilot light stands below it, outside the front door
    chalk, pilot = t.title, getattr(t, "light", None) or t.tint
    rooms, cuts = [(px0, py0, px1, py1)], []
    while len(rooms) < n:  # the largest room is divided, across its longer side, until there is a room for each
        a0, b0, a1, b1 = rooms.pop(max(range(len(rooms)), key=lambda k: (rooms[k][2] - rooms[k][0]) * (rooms[k][3] - rooms[k][1])))
        f = .36 + rng.random() * .28
        if a1 - a0 >= (b1 - b0) * 1.2:
            c = round(a0 + (a1 - a0) * f)
            rooms += [(a0, b0, c, b1), (c, b0, a1, b1)]
            cuts.append(("v", c, b0, b1))
        else:
            c = round(b0 + (b1 - b0) * f)
            rooms += [(a0, b0, a1, c), (a0, c, a1, b1)]
            cuts.append(("h", c, a0, a1))

    def shared(a, b, least):
        """The stretch of wall two rooms have in common, if it is long enough to hang a door in."""
        if a[2] == b[0] or b[2] == a[0]:
            lo, hi = max(a[1], b[1]), min(a[3], b[3])
            if hi - lo >= least:
                return "v", a[2] if a[2] == b[0] else a[0], lo, hi
        if a[3] == b[1] or b[3] == a[1]:
            lo, hi = max(a[0], b[0]), min(a[2], b[2])
            if hi - lo >= least:
                return "h", a[3] if a[3] == b[1] else a[1], lo, hi
        return None

    # the front door is in the bottom wall; every other room is reached from a room already reached, so no room is shut in
    front = min((k for k in range(n) if rooms[k][3] == py1), key=lambda k: abs((rooms[k][0] + rooms[k][2]) / 2 - (px0 + (px1 - px0) * .42)))
    fx = (rooms[front][0] + rooms[front][2]) / 2
    doors, gaps, reached = [("h", py1, fx - 11, fx + 11, rooms[front])], {("h", py1): [(fx - 11, fx + 11)]}, [front]
    for least in (34, 20, 9):
        grew = True
        while grew and len(reached) < n:
            grew = False
            for k in range(n):
                if k in reached:
                    continue
                for j in reached:
                    wall = shared(rooms[j], rooms[k], least)
                    if wall:
                        o, c, lo, hi = wall
                        wide = min(20, (hi - lo) * .5)
                        at = lo + wide / 2 + min(4, (hi - lo - wide) / 2) + rng.random() * max(hi - lo - wide - 8, 0)
                        doors.append((o, c, at - wide / 2, at + wide / 2, rooms[k]))
                        gaps.setdefault((o, c), []).append((at - wide / 2, at + wide / 2))
                        reached.append(k)
                        grew = True
                        break

    def bow(xa, ya, xb, yb):
        """A wall drawn by hand is never quite straight."""
        return f"Q{(xa + xb) / 2 + (rng.random() - .5) * 2.4:.1f} {(ya + yb) / 2 + (rng.random() - .5) * 2.4:.1f} {xb:.1f} {yb:.1f}"

    def stroke(line, width, wait):
        """Chalk: the line, and a thinner pull beside it that never lands quite on the first (so it is drawn twice, not copied)."""
        return (f'<path class="wall" pathLength="100" d="{line()}" stroke-width="{width}"{delay(wait)}/>'
                f'<path class="wall" pathLength="100" d="{line()}" stroke-width="{width * .42:.1f}" opacity=".45" transform="translate(1.2 1)"{delay(wait + .1)}/>')

    g0, g1 = gaps[("h", py1)][0]

    def outer():
        return f"M{g1:.1f} {py1}" + bow(g1, py1, px1, py1) + bow(px1, py1, px1, py0) + bow(px1, py0, px0, py0) + bow(px0, py0, px0, py1) + bow(px0, py1, g0, py1)

    def inner(o, c, lo, hi):
        d, at = "", lo
        for a, b in sorted(g for g in gaps.get((o, c), []) if lo <= g[0] and g[1] <= hi) + [(hi, hi)]:
            if a - at > .5:
                d += (f"M{c} {at:.1f}" + bow(c, at, c, a)) if o == "v" else (f"M{at:.1f} {c}" + bow(at, c, a, c))
            at = b
        return d
    walls = [stroke(outer, 3.4, .3)] + [stroke(lambda cut=cut: inner(*cut), 2.3, .7 + i * .9 / max(n - 1, 1)) for i, cut in enumerate(cuts)]
    leaves = []
    for i, (o, c, lo, hi, room) in enumerate(doors):
        wide, wait = hi - lo, 2.5 + i * 1.5 / n
        inward = (room[0] == c) if o == "v" else (room[3] == c)  # which side of the wall the door's own room is on
        place = (f"translate({c} {lo:.1f}) rotate(90)" if o == "v" else f"translate({lo:.1f} {c})") + ("" if inward else " scale(1 -1)")
        tx, ty = wide * math.cos(math.radians(76)), -wide * math.sin(math.radians(76))
        leaves.append(f'<g transform="{place}"><path class="swing"{delay(wait)} d="M0 0L{tx:.1f} {ty:.1f}" stroke-width="2.3"/>'
                      f'<path class="arrive"{delay(wait + .55)} d="M{tx:.1f} {ty:.1f}A{wide:.1f} {wide:.1f} 0 0 1 {wide:.1f} 0" stroke-width="1" opacity=".5"/></g>')
    # three fires: one at the heart of the plan, and one in each of the two largest rooms left
    mid = ((px0 + px1) / 2, (py0 + py1) / 2)
    by_heart = sorted(range(n), key=lambda k: math.dist(mid, ((rooms[k][0] + rooms[k][2]) / 2, (rooms[k][1] + rooms[k][3]) / 2)))
    lit = by_heart[:1] + sorted(by_heart[1:], key=lambda k: -(rooms[k][2] - rooms[k][0]) * (rooms[k][3] - rooms[k][1]))[:2]
    flame = ("M0 0C-.36 0 -.43 -.34 -.21 -.56C-.12 -.66 -.1 -.8 -.02 -1C.04 -.82 .3 -.66 .34 -.36C.37 -.16 .22 0 0 0Z")
    fires = []
    for i, k in enumerate(lit):
        a0, b0, a1, b1 = rooms[k]
        tall = min(46 if i == 0 else 34, (b1 - b0) * .56, (a1 - a0) * .8)
        x, y = (a0 + a1) / 2, (b0 + b1) / 2 + tall * .52
        fires.append(f'<g transform="translate({x:.1f} {y:.1f})"><g class="kindle"{delay(4.7 + i * .4)}>'
                     f'<circle cy="{-tall * .45:.1f}" r="{tall * 1.7:.1f}" fill="url(#warm)"/>'
                     f'<ellipse rx="{tall * .5:.1f}" ry="{tall * .15:.1f}" fill="none" stroke="{chalk}" stroke-width="1.4" opacity=".75"/>'
                     f'<g class="flicker"{delay(6.2 + i * .7)}><g transform="scale({tall:.1f})"><path d="{flame}" fill="{t.line}"/>'
                     f'<path d="{flame}" fill="{t.hi}" transform="translate(.03 -.03) scale(.56)"/>'
                     f'<path d="M-.2 -.05C-.12 -.2 .12 -.2 .2 -.05C.1 .02 -.1 .02 -.2 -.05Z" fill="{pilot}"/></g></g></g></g>')
    out = [scene_style([".wall { stroke-dasharray: 100; animation: draw 1.1s cubic-bezier(.4,0,.2,1) both; }",
                        ".swing { animation: swing 1s cubic-bezier(.3,1.2,.5,1) both; }",
                        ".kindle { animation: kindle .7s cubic-bezier(.2,1.4,.4,1) both; }",
                        ".flicker { animation: flicker 2.6s steps(8) infinite; }"],
                       ["@keyframes swing { 0% { opacity: 0; transform: rotate(76deg) } 30% { opacity: 1; transform: rotate(76deg) } 100% { opacity: 1; transform: none } }",
                        "@keyframes kindle { from { opacity: 0; transform: scale(.2) } to { opacity: 1; transform: none } }",
                        "@keyframes flicker { 0%, 100% { transform: none } 25% { transform: scale(.94,1.06) skewX(-2.5deg) } "
                        "55% { transform: scale(1.05,.95) skewX(2deg) } 80% { transform: scale(.98,1.03) } }"]),
           f'<defs><radialGradient id="warm"><stop offset="0" stop-color="#{t.line}" stop-opacity=".42"/><stop offset="1" stop-color="#{t.line}" stop-opacity="0"/></radialGradient></defs>',
           f'<g fill="none" stroke="{chalk}" stroke-linecap="round" stroke-linejoin="round" opacity=".93">{"".join(walls)}{"".join(leaves)}</g>']
    out += fires
    out.append(halo(fx, py1 + 10, 6, pilot))
    out.append(f'<circle class="arrive"{delay(.1)} cx="{fx:.1f}" cy="{py1 + 10:.1f}" r="4.2" fill="{pilot}"/>')
    return out, (f"a floor plan drawn in chalk, with {n} rooms, a door for each swinging open, three fires lit in turn, "
                 "and a small pilot light at the front door")

def m_sheet(t, rng, n):
    """A contact sheet: strips of film side by side, a frame for each thing counted, candles running across the frames,
    and a grease-pencil ring round the last one. The candles are illustration, never data."""
    n = n or 8
    x0, y0, x1, y1 = ZONE
    rows = 1 if n <= 5 else 2 if n <= 12 else 3
    per = math.ceil(n / rows)
    gap, end, between = 7, 9, 9
    fw = min((x1 - x0 - 2 * end - (per - 1) * gap) / per, 118)
    fh = fw * 2 / 3
    band = max(fh * .2, 7)
    tall = fh + 2 * band
    top = (y0 + y1) / 2 - (rows * tall + (rows - 1) * between) / 2
    each = 3 if fw >= 60 else 2 if fw >= 34 else 1  # candles in a frame
    v, walk = 0.0, []
    for _ in range(n * each):
        o = v
        v += (rng.random() - .38) * .9
        walk.append((o, v, max(o, v) + rng.random() * .4, min(o, v) - rng.random() * .4))
    spans = [(min(c[3] for c in walk[i:i + each]), max(c[2] for c in walk[i:i + each])) for i in range(0, n * each, each)]
    unit = (fh - 12) / max(b - a for a, b in spans)  # one scale for every frame; each frame is centred on its own candles
    film, cw = mix(t.ground_a, t.line, .24), fw / (each * 2.1)
    strips, k, ring = [], 0, ""
    for r in range(rows):
        count = min(per, n - k)
        wide = count * fw + (count - 1) * gap + 2 * end
        sx = x0 + (x1 - x0 - wide) * (rng.random() * .6 if count < per else .5)
        sy = top + r * (tall + between)
        hw, hh, pitch = fw / 8.5, band * .46, wide / round(wide / (fw / 4))
        holes = "".join(f"M{sx + (j + .5) * pitch - hw / 2:.1f} {y:.1f}h{hw:.1f}v{hh:.1f}h{-hw:.1f}z"
                        for j in range(round(wide / pitch)) for y in (sy + (band - hh) / 2, sy + tall - (band + hh) / 2))
        marks = [f'<rect x="{sx:.1f}" y="{sy:.1f}" width="{wide:.1f}" height="{tall:.1f}" rx="2.5" fill="{film}"/><path d="{holes}" fill="{t.ground_b}"/>']
        for j in range(count):
            fx, fy, wait = sx + end + j * (fw + gap), sy + band, .4 + k * 2.6 / n
            box = f'x="{fx:.1f}" y="{fy:.1f}" width="{fw:.1f}" height="{fh:.1f}"'
            inside = ""
            for c in range(each):
                o, cl, h, l = (fy + fh / 2 - (q - sum(spans[k]) / 2) * unit for q in walk[k * each + c])
                cx, up = fx + fw * (c + .5) / each, cl <= o  # on the page, up is a smaller y
                colour = t.line if up else t.dim
                body = f'fill="{colour}"' if up else f'fill="{t.pit}" stroke="{colour}" stroke-width="1.3"'
                inside += (f'<path d="M{cx:.1f} {h:.1f}V{l:.1f}" stroke="{colour}" stroke-width="1.3"/>'
                           f'<rect x="{cx - cw / 2:.1f}" y="{min(o, cl):.1f}" width="{cw:.1f}" height="{max(abs(o - cl), 2):.1f}" {body}/>')
            marks.append(f'<g class="arrive"{delay(wait)}><rect {box} fill="{t.pit}" stroke="{t.dim}" stroke-width="1"/>{inside}</g>'
                         f'<rect class="flash"{delay(wait)} {box} fill="{t.title}"/>')
            k += 1
            if k == n:  # the photographer's choice: a ring in grease pencil, drawn by hand, its end running past its start
                mx, my, a0 = fx + fw / 2, fy + fh / 2, 200 + rng.random() * 30
                pts = []
                for i in range(15):
                    a, m = math.radians(a0 + i * 400 / 14), 1 + .11 * i / 14 + (rng.random() - .5) * .05
                    pts.append((mx + fw * .64 * m * math.cos(a), my + fh * .78 * m * math.sin(a)))
                d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}" + "".join(
                    f"Q{pts[i][0]:.1f} {pts[i][1]:.1f} {(pts[i][0] + pts[i + 1][0]) / 2:.1f} {(pts[i][1] + pts[i + 1][1]) / 2:.1f}" for i in range(1, 14))
                ring = f'<rect class="lightbox" {box} fill="{t.line}"/>' + line_path(d, t.title, 2.6, cls="pick", start=3.3)
        strips.append(f'<g transform="rotate({(rng.random() - .5) * 1.5:.2f} {sx + wide / 2:.1f} {sy + tall / 2:.1f})">{"".join(marks)}{ring if k == n else ""}</g>')
    out = [scene_style([".flash { animation: flash .9s ease-out forwards; }",
                        ".pick { stroke-dasharray: 100; animation: draw .9s cubic-bezier(.4,0,.2,1) both; }",
                        ".lightbox { animation: lightbox 7s steps(42) 4.6s infinite; }"],
                       ["@keyframes flash { from { opacity: .85 } to { opacity: 0 } }",
                        "@keyframes lightbox { 0%, 100% { opacity: 0 } 50% { opacity: .16 } }",
                        ".flash, .lightbox { opacity: 0 }"])]
    return out + strips, (f"a contact sheet of {n} frames, exposed one by one, with candles running across them and a grease-pencil ring "
                          "round the last; the candles are illustration, not data")


def m_road(t, rng, n):
    """A road at night: a lamp for each thing counted comes on, near to far; the faint stars come out along the Milky Way, which
    meets the road where it ends; then first light at the horizon. The seven bright stars are placed as the Southern Cross and its
    Pointers, from approximate positions: a southern sky. A banner for a northern road would want other stars.
    The lamps stop at twelve however many things are counted: past twelve the far ones would be specks on the horizon,
    and the sentence says how many are drawn."""
    n = min(n or 7, 12)
    lamp, star = getattr(t, "light", None) or t.hi, t.title
    hz, foot = 166.0, 252.0
    vx = 748 + rng.random() * 24
    p = ((1016 + rng.random() * 36, foot), (1000, 214), (vx + 170, hz + 12), (vx, hz))  # the middle of the road, near to far

    def at(u):
        return tuple((1 - u) ** 3 * p[0][i] + 3 * (1 - u) ** 2 * u * p[1][i] + 3 * (1 - u) * u ** 2 * p[2][i] + u ** 3 * p[3][i] for i in (0, 1))

    def across(s):
        """The middle of the road at a nearness s: 1 at the foot of the picture, 0 at the horizon."""
        y, lo, hi = hz + s * (foot - hz), 0.0, 1.0
        for _ in range(24):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if at(m)[1] > y else (lo, m)
        return at(lo)[0], y

    def half(s):
        return 86 * s + .8
    near = (1, .8, .62, .46, .33, .22, .13, .06, 0)
    road = ("M" + " L".join(f"{across(s)[0] + half(s):.1f} {across(s)[1]:.1f}" for s in near)
            + " L" + " L".join(f"{across(s)[0] - half(s):.1f} {across(s)[1]:.1f}" for s in reversed(near)) + "Z")
    dashes = ""
    for j in range(13):
        a, b = .97 * .78 ** j, .97 * .78 ** j * .88
        (ax, ay), (bx, by) = across(a), across(b)
        dashes += f"M{ax - 1.7 * a:.1f} {ay:.1f}L{ax + 1.7 * a:.1f} {ay:.1f}L{bx + 1.7 * b:.1f} {by:.1f}L{bx - 1.7 * b:.1f} {by:.1f}Z"
    # the sky: the Milky Way climbs from where the road ends; the Cross and the Pointers lie along it
    lean = -38  # steeper than the line of lamp heads, so no lamp stands in front of the Cross
    dx, dy = math.cos(math.radians(lean)), math.sin(math.radians(lean))
    dots = {1.1: "", 1.7: "", 2.4: ""}
    for i in range(78):
        if i < 58:
            u, off = 26 + rng.random() * 250, rng.gauss(0, 15)
            x, y = vx + u * dx - off * dy, hz + u * dy + off * dx
        else:
            x, y = 690 + rng.random() * 500, 10 + rng.random() * 132
        size = (1.1, 1.1, 1.1, 1.7, 1.7, 2.4)[int(rng.random() * 6)]
        if 668 < x < 1192 and 8 < y < hz - 9:
            dots[size] += f"M{x:.1f} {y:.1f}h.01"
    faint = "".join(f'<path d="{d}" stroke-width="{w}" opacity="{.38 + w * .22:.2f}"/>' for w, d in dots.items() if d)
    cx, cy, turn = vx + 186 * dx, hz + 186 * dy, math.radians(180 + lean - 176.5)  # the Pointers lie down the band from the Cross
    bright = ""
    for i, (ex, ny, r) in enumerate(((.42, 3.3, 2.2), (-2.2, -.1, 2.0), (-.15, -2.7, 1.8), (1.85, -1.1, 1.3), (1.08, .6, .9), (-11.7, .6, 2.2), (-16.2, 1.0, 2.6))):
        x, y = cx + 7 * (ex * math.cos(turn) - ny * math.sin(turn)), cy + 7 * (ex * math.sin(turn) + ny * math.cos(turn))
        bright += f'<circle{" class=" + chr(34) + "twinkle" + chr(34) if i == 6 else ""} cx="{x:.1f}" cy="{y:.1f}" r="{r}"/>'
    land = "M640 %.1f" % (hz + 1) + "".join(
        f"L{x} {hz + 1 - min(1, abs(x - vx) / 130) * (3 + 5 * (1 + math.sin(x / 83 + vx)) / 2 + 3 * (1 + math.sin(x / 37)) / 2):.1f}" for x in range(660, 1201, 30)) + f"V{H}H640Z"
    lamps = []
    q = (.075 / .9) ** (1 / (n - 1))
    for i in range(n):
        s = .9 * q ** i
        mx, y = across(s)
        bx, topy = mx + half(s) + 15 * s, hz - 1.3 * (y - hz)
        hx, hy = bx - 22 * s, topy - 3 * s
        breath = ' class="b478"' if i == 0 else ""
        lamps.append(f'<g class="arrive"{delay(.6 + i * 2.4 / n)}><ellipse cx="{bx - 34 * s:.1f}" cy="{y - 2 * s:.1f}" rx="{64 * s + 2:.1f}" ry="{12 * s + 1:.1f}" fill="url(#lamp)" opacity=".8"/>'
                     f'<path d="M{bx:.1f} {y:.1f}V{topy + 6 * s:.1f}Q{bx:.1f} {topy - 3 * s:.1f} {hx:.1f} {hy:.1f}" fill="none" stroke="{mix(t.ground_a, t.tint, .42)}" stroke-width="{max(2.6 * s, .8):.1f}" stroke-linecap="round"/>'
                     f'<circle{breath} cx="{hx:.1f}" cy="{hy:.1f}" r="{30 * s + 3:.1f}" fill="url(#lamp)"/><circle cx="{hx:.1f}" cy="{hy:.1f}" r="{max(4.4 * s, 1.1):.1f}" fill="{lamp}"/></g>')
    dawn, dark = mix(lamp, t.tint, .45), mix(t.ground_b, "000000", .4)
    out = [scene_style([".night { animation: arrive 3.4s ease-in 1.2s both; }",
                        ".firstlight { animation: arrive 2.6s ease-out 4s both; }",
                        ".b478 { transform-box: fill-box; transform-origin: center; animation: b478 19s steps(40) 7s infinite; }",
                        ".twinkle { animation: twinkle 5s steps(30) 2s infinite; }"],
                       ["@keyframes b478 { 0%, 100% { transform: scale(1) } 21%, 58% { transform: scale(1.18) } }",
                        "@keyframes twinkle { 0%, 100% { opacity: 1 } 50% { opacity: .4 } }"]),
           f'<defs><radialGradient id="lamp"><stop offset="0" stop-color="#{lamp}" stop-opacity=".5"/><stop offset="1" stop-color="#{lamp}" stop-opacity="0"/></radialGradient>'
           f'<radialGradient id="milk"><stop offset="0" stop-color="#{star}" stop-opacity=".17"/><stop offset="1" stop-color="#{star}" stop-opacity="0"/></radialGradient>'
           f'<radialGradient id="first"><stop offset="0" stop-color="#{dawn}" stop-opacity=".62"/><stop offset="1" stop-color="#{dawn}" stop-opacity="0"/></radialGradient>'
           f'<linearGradient id="land" gradientUnits="userSpaceOnUse" x1="640" y1="0" x2="780" y2="0"><stop offset="0" stop-color="#{dark}" stop-opacity="0"/><stop offset="1" stop-color="#{dark}"/></linearGradient></defs>',
           f'<g class="night"><ellipse cx="{vx + 140 * dx:.1f}" cy="{hz + 140 * dy:.1f}" rx="190" ry="38" fill="url(#milk)" transform="rotate({lean} {vx + 140 * dx:.1f} {hz + 140 * dy:.1f})"/>'
           f'<g fill="none" stroke="{star}" stroke-linecap="round">{faint}</g></g>',
           f'<g fill="{star}">{bright}</g>',
           f'<ellipse class="firstlight" cx="{vx + 215:.1f}" cy="{hz + 4}" rx="310" ry="40" fill="url(#first)"/>',
           f'<path d="{land}" fill="url(#land)"/>',
           f'<path d="{road}" fill="{mix(t.ground_b, t.tint, .1)}"/><path d="{dashes}" fill="{star}" opacity=".5"/>']
    return out + lamps[::-1], (f"a road at night, where {n} lamps come on one by one, near to far; the faint stars come out along the Milky Way, "
                               "which meets the road where it ends; then first light at the horizon")


def m_prism(t, rng, n):
    """Light enters a prism and leaves as feathers, one for each thing counted and each its own colour, laid down like watercolour."""
    n = n or 7
    rx, ry, ink = 770, 159, t.title  # where the light leaves the glass

    def room(a):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        return min((1166 - rx) / ca, (ry - 26) / -sa if sa < 0 else 9e9, (226 - ry) / sa if sa > 0 else 9e9, 400)
    lo, hi = 0.0, 2e4
    for _ in range(40):  # the short feathers at the top get more of the fan each, so they do not crowd
        k, a, angles = (lo + hi) / 2, -66.0, [-66.0]
        for _ in range(n - 1):
            a = min(a + k / (room(a) * .68), 80)
            angles.append(a)
        lo, hi = (k, hi) if a < 14 else (lo, k)
    out = [scene_style([".beam { stroke-dasharray: 100; animation: draw .9s ease-out both; }",
                        ".fan { animation: fan .8s cubic-bezier(.2,.9,.3,1) both; }",
                        ".stir { animation: stir 9s steps(27) 5s infinite; }",
                        ".glint { animation: glint 6s steps(36) 4s infinite; }"],
                       ["@keyframes fan { from { opacity: 0; transform: rotate(-12deg) scale(.4) } to { opacity: 1; transform: none } }",
                        "@keyframes stir { 0%, 100% { transform: none } 50% { transform: rotate(2.4deg) } }",
                        "@keyframes glint { 0%, 100% { opacity: .5 } 50% { opacity: 1 } }"]),
           f'<g fill="none" stroke="{ink}" stroke-linecap="round"><path class="beam" pathLength="100" d="M650 186L734 159" stroke-width="7" opacity=".14"{delay(.2)}/>'
           f'<path class="beam" pathLength="100" d="M650 186L734 159" stroke-width="2.2"{delay(.2)}/><path class="arrive" d="M734 159H770" stroke-width="1.6" opacity=".45"{delay(.9)}/></g>',
           f'<path class="arrive" d="M752 128L716 190H788Z" fill="{t.tint}" fill-opacity=".1" stroke="{ink}" stroke-width="1.6" stroke-linejoin="round"{delay(.2)}/>',
           f'<path class="glint" d="M745 147L728 177" fill="none" stroke="{ink}" stroke-width="2.2" stroke-linecap="round" opacity=".5"/>']
    for i, a in enumerate(angles):
        reach = room(a) * (.86 + rng.random() * .1)
        f = min(max(reach * .48, 78), 150, reach - 30)
        start, wv = reach - f, f * .25
        c = f * .08 * (1 if a < -24 else -1)  # feathers curl away from the middle of the fan
        hue = mix("".join(f"{round(v * 255):02x}" for v in colorsys.hls_to_rgb(((348 + i * 302 / (n - 1)) % 360) / 360, .7, .62)), t.tint, .1)
        vane = (f"M{f * .14:.1f} {-c * .45:.1f}C{f * .3:.1f} {-wv * .62 - c * 1.2:.1f} {f * .7:.1f} {-wv * .5 - c * 1.2:.1f} {f:.1f} 0"
                f"C{f * .74:.1f} {wv * .42 - c * 1.2:.1f} {f * .36:.1f} {wv * .5 - c * 1.2:.1f} {f * .14:.1f} {-c * .45:.1f}Z")
        slits = (f"M{f * .5:.1f} {-wv * .58 - c:.1f}L{f * .44:.1f} {-c - 1.5:.1f}M{f * .69:.1f} {wv * .42 - c * .9:.1f}L{f * .61:.1f} {-c * .9 + 1.5:.1f}")
        feather = (f'<path d="{vane}" fill="none" stroke="{hue}" stroke-width="{wv * .42:.1f}" stroke-linejoin="round" opacity=".13"/>'
                   f'<path d="{vane}" fill="{hue}" fill-opacity=".5" stroke="{hue}" stroke-opacity=".8" stroke-width="1.1"/>'
                   f'<path d="{slits}" fill="none" stroke="{t.ground_a}" stroke-width="1.5" stroke-linecap="round"/>'
                   f'<path d="M0 0Q{f * .5:.1f} {-c * 2:.1f} {f:.1f} 0" fill="none" stroke="{mix(hue, "ffffff", .6)}" stroke-width="1.4" stroke-linecap="round"/>')
        if i == n - 1:
            feather = f'<g class="stir">{feather}</g>'
        out.append(f'<g transform="translate({rx} {ry}) rotate({a:.1f})"><g class="fan"{delay(1 + i * 2.4 / n)}><path d="M12 0H{start:.1f}" stroke="{hue}" stroke-width="1.2" opacity=".4"/>'
                   f'<g transform="translate({start:.1f} 0)">{feather}</g></g></g>')
    return out, f"light enters a prism and leaves as {n} feathers, each its own colour, fanning out one by one"


def m_lawn(t, rng, n):
    """A working day on a lawn: the sun comes up over the hedge, and a mower cuts a stripe for each thing counted, back and
    forth, then parks where it finished. Mown away from the eye, grass looks light; mown toward it, dark: so the passes
    alternate as a real lawn does. Below the hedge lie a mulch bed and its shrubs; a breeze moves the tufts at the edging."""
    n = n or 7
    near, far, bed = 247.0, 98.0, 86.0  # the lawn runs from the rail up to the edging; the mulch bed lies beyond it
    nx0, nx1, fx0, fx1 = 662.0, 1206.0, 742.0, 1150.0

    def at(u, d):
        """A point on the lawn: u across it (0 left, 1 right), d into it (0 at the near edge, 1 at the edging)."""
        x0, x1 = nx0 + (fx0 - nx0) * d, nx1 + (fx1 - nx1) * d
        return x0 + u * (x1 - x0), near - (near - far) * d

    def quad(u0, u1, ox=0.0, oy=0.0):
        """One stripe, from the near edge to the edging, drawn relative to (ox, oy)."""
        return "M" + " L".join(f"{x - ox:.1f} {y - oy:.1f}" for x, y in (at(u0, 0), at(u1, 0), at(u1, 1), at(u0, 1))) + "Z"
    light, dark = mix(t.line, t.tint, .2), mix(t.mid, t.line, .3)
    unmown, blade = mix(t.mid, t.ground_a, .55), mix(t.line, t.ground_a, .4)
    soil, leaf = mix("4a2e17", t.ground_a, .2), mix(t.deep, t.ground_a, .25)
    sun, sky = mix(t.tint, "fde68a", .55), mix(t.line, t.ground_a, .4)
    ticks = ""
    for _ in range(80):  # blades on the unmown lawn, seen only before the mower reaches them
        u, d = rng.random(), rng.random() * .97
        x, y = at(u, d)
        h = 2 + (1 - d) * 4.5
        ticks += f"M{x:.1f} {y:.1f}l{(rng.random() - .5) * 2.4:.1f} {-h:.1f}"
    per = min(.62, 6.2 / n)  # a pass for each stripe; the whole lawn takes about six seconds, whatever the count
    t0, cut = 1.0, per * .92  # the first pass starts once the sun is up; the rest of each pass is the turn at the end
    deep = near - far + 4
    whole = t0 + n * per

    def mower_at(i, p):
        """Where the mower is, how big it looks and which way it faces, a fraction p of the way along pass i."""
        away = i % 2 == 0
        d = min(max((p if away else 1 - p) * 1.02 - .01, 0), 1)  # the deck rides the cut's leading edge
        x, y = at((i + .5) / n, d)
        s = 1.6 * (1 - .4 * d)  # the mower is drawn small and set at this size, smaller the further it goes
        return x, y, s, 0 if away else 180

    def place(x, y, s, r, css=True):
        if css:
            return f"transform: translate({x:.1f}px, {y:.1f}px) scale({s:.3f}, {s * .72:.3f}) rotate({r}deg)"
        return f"translate({x:.1f} {y:.1f}) scale({s:.3f} {s * .72:.3f}) rotate({r})"
    parked = mower_at(n - 1, 1)
    first = mower_at(0, 0)

    def pc(sec):
        return f"{sec / whole * 100:.2f}%"
    route = [f"0% {{ {place(*parked)}; opacity: 0 }}", f"{pc(max(t0 - .6, .05))} {{ {place(*first)}; opacity: 0 }}",
             f"{pc(t0 - .15)} {{ {place(*first)}; opacity: 1 }}"]
    for i in range(n):
        a = t0 + i * per
        route += [f"{pc(a)} {{ {place(*mower_at(i, 0))} }}", f"{pc(a + cut)} {{ {place(*mower_at(i, 1))} }}"]
    route.append(f"100% {{ {place(*parked)}; opacity: 1 }}")
    out = [scene_style([f".away {{ animation: away {cut:.2f}s linear both; }}",
                        f".back {{ animation: back {cut:.2f}s linear both; }}",
                        f".mow {{ animation: mow {whole:.2f}s linear both; }}",
                        f".spray {{ animation: spray {whole:.2f}s linear both; }}",
                        ".morning { animation: arrive 2.4s ease-out .1s both; }",
                        ".rise { animation: rise 2.2s cubic-bezier(.2,.7,.3,1) .1s both; }",
                        f".sheen {{ animation: sheen 10s steps(30) {whole + .8:.1f}s infinite; }}",
                        f".sway {{ animation: sway 4s steps(16) {whole + .4:.1f}s infinite; }}"],
                       [f"@keyframes away {{ from {{ transform: translateY({deep:.0f}px) }} to {{ transform: none }} }}",
                        f"@keyframes back {{ from {{ transform: translateY({-deep:.0f}px) }} to {{ transform: none }} }}",
                        "@keyframes mow { " + " ".join(route) + " }",
                        f"@keyframes spray {{ 0%, {pc(t0 - .15)} {{ opacity: 0 }} {pc(t0)} {{ opacity: 1 }} {pc(t0 + (n - 1) * per + cut - .1)} {{ opacity: 1 }} 100% {{ opacity: 0 }} }}",
                        "@keyframes rise { from { transform: translateY(46px); opacity: .3 } to { transform: none; opacity: 1 } }",
                        "@keyframes sheen { 0%, 100% { opacity: 0 } 50% { opacity: .18 } }",
                        "@keyframes sway { 0%, 100% { transform: none } 50% { transform: skewX(-8deg) } }",
                        ".sheen, .spray { opacity: 0 }"]),
           f'<defs><linearGradient id="haze" gradientUnits="userSpaceOnUse" x1="0" y1="{near}" x2="0" y2="{far}">'
           f'<stop offset="0" stop-color="#{t.ground_b}" stop-opacity="0"/><stop offset="1" stop-color="#{t.ground_b}" stop-opacity=".42"/></linearGradient>'
           f'<radialGradient id="sky"><stop offset="0" stop-color="#{sky}" stop-opacity=".85"/><stop offset=".55" stop-color="#{sky}" stop-opacity=".35"/>'
           f'<stop offset="1" stop-color="#{sky}" stop-opacity="0"/></radialGradient>'
           f'<radialGradient id="sunglow"><stop offset="0" stop-color="#{sun}" stop-opacity=".6"/><stop offset="1" stop-color="#{sun}" stop-opacity="0"/></radialGradient></defs>']
    # morning: the sky over the hedge warms and the sun comes up behind it, before the first pass
    (ex0, ey), (ex1, _) = at(0, 1), at(1, 1)
    sx = ex1 - 34 - rng.random() * 40
    out.append(f'<ellipse class="morning" cx="{sx - 60:.1f}" cy="{bed - 20:.0f}" rx="360" ry="78" fill="url(#sky)"/>')
    out.append(f'<g class="rise"><circle cx="{sx:.1f}" cy="36" r="48" fill="url(#sunglow)"/><circle cx="{sx:.1f}" cy="36" r="13" fill="{sun}"/></g>')
    out.append(f'<path d="{quad(0, 1)}" fill="{unmown}"/>')
    out.append(f'<path d="{ticks}" stroke="{blade}" stroke-width="1.2" stroke-linecap="round"/>')
    sheen, clips = [], []
    for i in range(n):
        u0, u1 = i / n, min((i + 1) / n + .002, 1)
        away = i % 2 == 0  # the first pass goes away from the eye, the next comes back toward it
        # each stripe is its own shape, and the mown grass slides into it behind the mower
        clips.append(f'<clipPath id="mow{i}"><path d="{quad(u0, u1)}"/></clipPath>')
        bx0, bx1 = min(at(u0, 0)[0], at(u0, 1)[0]), max(at(u1, 0)[0], at(u1, 1)[0])
        out.append(f'<g clip-path="url(#mow{i})"><rect class="{"away" if away else "back"}"{delay(t0 + i * per)} x="{bx0 - 1:.1f}" y="{far - 2:.1f}" '
                   f'width="{bx1 - bx0 + 2:.1f}" height="{deep:.0f}" fill="{light if away else dark}"/></g>')
        if away:
            sheen.append(quad(u0, u1))
    out[1] = out[1].replace("</defs>", "".join(clips) + "</defs>")  # the stripes' clips join the defs at the top
    out.append(f'<path class="sheen" d="{"".join(sheen)}" fill="{t.tint}"/>')
    out.append(f'<path d="{quad(0, 1)}" fill="url(#haze)"/>')
    # the hedge, the mulch bed and its shrubs, and the edging
    hedge = ""
    x = ex0 - 46
    while x < W + 20:
        r = 12 + rng.random() * 8
        hedge += f'<circle cx="{x:.1f}" cy="{bed - 21 - rng.random() * 7:.1f}" r="{r:.1f}"/>'
        x += r * 1.2
    out.append(f'<g fill="{leaf}">{hedge}<rect x="{ex0 - 46:.1f}" y="{bed - 24:.1f}" width="{W - ex0 + 66:.1f}" height="16"/></g>')
    out.append(f'<path d="M{ex0 - 34:.1f} {ey + .5:.1f}L{ex1 + 40:.1f} {ey + .5:.1f}L{ex1 + 40:.1f} {bed - 9:.1f}L{ex0 - 34:.1f} {bed - 9:.1f}Z" fill="{soil}"/>')
    flecks = "".join(f"M{ex0 - 30 + rng.random() * (ex1 - ex0 + 66):.1f} {bed - 7 + rng.random() * (ey - bed + 6):.1f}h2" for _ in range(40))
    out.append(f'<path d="{flecks}" stroke="{mix(soil, "c08a4a", .35)}" stroke-width="1.2" stroke-linecap="round"/>')
    shrubs = ""
    for k in range(4):
        sx, s = ex0 + 34 + (k + .2 + rng.random() * .6) * (ex1 - ex0 - 68) / 4, .8 + rng.random() * .4
        shrubs += (f'<circle cx="{sx - 7 * s:.1f}" cy="{bed - 3:.1f}" r="{7 * s:.1f}" fill="{mix(t.mid, leaf, .45)}"/>'
                   f'<circle cx="{sx + 7 * s:.1f}" cy="{bed - 3:.1f}" r="{7 * s:.1f}" fill="{mix(t.mid, leaf, .45)}"/>'
                   f'<circle cx="{sx:.1f}" cy="{bed - 7 * s:.1f}" r="{9 * s:.1f}" fill="{mix(t.mid, leaf, .3)}"/>'
                   f'<circle cx="{sx - 3 * s:.1f}" cy="{bed - 10 * s:.1f}" r="{3.4 * s:.1f}" fill="{mix(t.line, leaf, .45)}"/>')
    out.append(shrubs)
    out.append(f'<path d="M{ex0:.1f} {ey:.1f}L{ex1:.1f} {ey:.1f}" stroke="{t.tint}" stroke-width="1.4" opacity=".5"/>')
    tufts = ""
    for k in range(10):
        tx = ex0 + 8 + k * (ex1 - ex0 - 16) / 9 + (rng.random() - .5) * 10
        tufts += f'<g transform="translate({tx:.1f} {ey + 1:.1f})"><path class="sway" d="M-3 0l-1.6 -6M0 0l.4 -8M3 0l2 -6"/></g>'
    out.append(f'<g fill="none" stroke="{t.line}" stroke-width="1.3" stroke-linecap="round">{tufts}</g>')
    # the mower, seen from above and behind: a deck, four wheels, the handle toward the one pushing it, and clippings
    # thrown from its side while it cuts. Facing away it is drawn as is; coming back it is turned round.
    deck, ink = t.title, t.ground_b
    out.append(f'<g class="mow" transform="{place(*parked, css=False)}">'
               f'<g class="spray" fill="{light}"><circle cx="17" cy="-3" r="1.6"/><circle cx="22" cy="0" r="1.3"/><circle cx="19" cy="4" r="1.2"/><circle cx="25" cy="-5" r="1"/></g>'
               f'<g fill="{ink}"><rect x="-13" y="-11" width="4" height="7" rx="1.5"/><rect x="9" y="-11" width="4" height="7" rx="1.5"/>'
               f'<rect x="-13" y="3" width="4" height="7" rx="1.5"/><rect x="9" y="3" width="4" height="7" rx="1.5"/></g>'
               f'<rect x="-11" y="-12" width="22" height="20" rx="6" fill="{deck}" stroke="{ink}" stroke-width="1.5"/>'
               f'<circle cx="0" cy="-2" r="4.2" fill="{t.mid}" stroke="{ink}" stroke-width="1.2"/>'
               f'<path d="M-7 7L-8 22M7 7L8 22M-9.5 22H9.5" fill="none" stroke="{deck}" stroke-width="2.4" stroke-linecap="round"/></g>')
    return out, (f"a working day: the sun comes up over a hedge, and a mower cuts the lawn in {n} stripes, one by one, back and "
                 "forth, so they lie light and dark in turn, below a mulch bed and its shrubs, then parks where it finished")


def m_rosette(t, rng, n):
    """A drafting compass draws one circle, then a circle for each thing counted around it, and where they meet a rosette
    appears: precise, and drawn by hand. A light then walks the ring, one circle at a time."""
    n = n or 12
    cx, cy, r = 944.0, 125.0, 48.0
    rest = -35 - rng.random() * 30  # where the compass comes to rest, in degrees
    pencil = t.title

    def circle_from(x, y, a):
        """A circle as one path, begun at angle a (degrees) and drawn clockwise, so a dash can draw it from there."""
        ax, ay = x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))
        bx, by = x - r * math.cos(math.radians(a)), y - r * math.sin(math.radians(a))
        return f"M{ax:.1f} {ay:.1f}A{r:.0f} {r:.0f} 0 0 1 {bx:.1f} {by:.1f}A{r:.0f} {r:.0f} 0 0 1 {ax:.1f} {ay:.1f}"
    out = [scene_style([".pass { stroke-dasharray: 100; animation: draw .7s linear both; }",
                        ".first { stroke-dasharray: 100; animation: draw 1.4s cubic-bezier(.45,0,.55,1) .3s both; }",
                        ".turn { animation: turn 1.4s cubic-bezier(.45,0,.55,1) .3s both; }",
                        ".walk { animation: walk " + f"{n * 1.1:.1f}s steps({n}) 6s infinite; }}"],
                       ["@keyframes turn { from { transform: rotate(-360deg) } to { transform: none } }",
                        "@keyframes walk { from { transform: none; opacity: .85 } to { transform: rotate(360deg); opacity: .85 } }",
                        ".walk { opacity: 0 }"])]
    # the drawing is set out first: a line across and a line down through the centre, and the circle the rosette will fill
    out.append(f'<g class="arrive"{delay(.05)} fill="none" stroke="{t.dim}" stroke-width="1" stroke-dasharray="3 6">'
               f'<path d="M{ZONE[0] + 20} {cy:.1f}H{ZONE[2] + 10}M{cx:.1f} {ZONE[1] + 2}V{ZONE[3] - 2}"/>'
               f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{2 * r:.0f}" stroke-dasharray="2 5"/></g>')
    lenses, rings, pins = [], [], []
    for k in range(n):
        a = -90 + k * 360 / n
        kx, ky = cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))
        wait = 1.9 + k * 2.6 / n
        # the vesica where this circle and the first one overlap
        p1 = (cx + r * math.cos(math.radians(a - 60)), cy + r * math.sin(math.radians(a - 60)))
        p2 = (cx + r * math.cos(math.radians(a + 60)), cy + r * math.sin(math.radians(a + 60)))
        lenses.append(f'<path class="arrive"{delay(wait + .6)} d="M{p1[0]:.1f} {p1[1]:.1f}A{r:.0f} {r:.0f} 0 0 1 {p2[0]:.1f} {p2[1]:.1f}A{r:.0f} {r:.0f} 0 0 1 {p1[0]:.1f} {p1[1]:.1f}Z"/>')
        rings.append(f'<path class="pass" pathLength="100" d="{circle_from(kx, ky, a)}"{delay(wait)}/>')
        pins.append(f'<circle class="arrive"{delay(wait - .15)} cx="{kx:.1f}" cy="{ky:.1f}" r="1.8"/>')
    out.append(f'<g fill="{t.line}" fill-opacity="{min(.13, 1.56 / n):.3f}">{"".join(lenses)}</g>')  # many petals overlap, so each is fainter
    out.append(f'<g fill="none" stroke="{t.hi}" stroke-width="1.5" opacity=".9">{"".join(rings)}</g>')
    out.append(f'<g fill="{t.hi}">{"".join(pins)}</g>')
    out.append(f'<path class="first" pathLength="100" d="{circle_from(cx, cy, rest)}" fill="none" stroke="{pencil}" stroke-width="2"/>')
    # one circle of the ring, lit, that steps round to the next and the next: each in its turn
    out.append(f'<g transform="translate({cx:.1f} {cy:.1f})"><g class="walk"><circle cx="0" cy="{-r:.0f}" r="{r:.0f}" fill="none" stroke="{t.tint}" stroke-width="2"/></g></g>')
    out.append(f'<circle class="breathe" cx="{cx:.1f}" cy="{cy:.1f}" r="4" fill="{t.tint}"/>')
    # the compass, seen from above: the needle in the centre, the hinge and its knob, the pencil on the line it drew
    hx = r * .52
    out.append(f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({rest:.1f})"><g class="turn">'
               f'<path d="M0 0L{hx:.1f} -4.5L{r:.1f} 0" fill="none" stroke="{t.ground_b}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
               f'<path d="M0 0L{hx:.1f} -4.5L{r:.1f} 0" fill="none" stroke="{t.title}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
               f'<circle cx="{hx:.1f}" cy="-4.5" r="5" fill="{t.ground_b}" stroke="{t.title}" stroke-width="2"/>'
               f'<circle cx="{r:.1f}" cy="0" r="2.6" fill="{t.line}"/><circle cx="0" cy="0" r="1.6" fill="{t.title}"/></g></g>')
    return out, (f"a drafting compass draws one circle, then {n} more around it one by one, and where they meet a rosette "
                 "appears; a light then walks the ring, one circle at a time")


MOTIFS = {"path": (m_path, "a road: a sequence of stops, onboarding, a method"),
          "mycelium": (m_mycelium, "a network: people or repositories that feed each other"),
          "seed": (m_seed, "a beginning: thin threads leave one point and find each other"),
          "waves": (m_waves, "a practice or a rhythm: sun, circle, sea"),
          "polygon": (m_polygon, "a form with named parts (--count is its sides)"),
          "arch": (m_arch, "a threshold: a front door, a law, something that holds up"),
          "candles": (m_candles, "markets: illustration only, never real data, never a real pair"),
          "chain": (m_chain, "a blockchain repository: linked blocks; illustration only, never a real chain's data"),
          "unbound": (m_unbound, "getting free: a chain whose middle link has opened, its ends lifting apart, light through the gap"),
          "proposal": (m_proposal, "a proposals repository: numbered pages on a desk, a thread over them, a seal on the front page (--labels, --glyph, --accent)"),
          "constellation": (m_constellation, "a library or a map: many things, one sky"),
          "house": (m_house, "a scene, a home with rooms: a floor plan in chalk, a door for each (--count), three fires, a pilot light (--light)"),
          "sheet": (m_sheet, "a scene, a photographer who trades: a contact sheet, a frame for each (--count), candles across them, one ringed"),
          "road": (m_road, "a scene, a night road: a lamp for each (--count, coloured by --light) under the Milky Way, then first light"),
          "prism": (m_prism, "a scene, light becoming many: a prism, and a feather of its own colour for each (--count)"),
          "lawn": (m_lawn, "a scene, a working day on a lawn: the sun up over a hedge, a mower cutting a stripe for each (--count), back and forth, then parked"),
          "rosette": (m_rosette, "a scene, a drafting compass: one circle, then a circle for each (--count) around it, and the rosette they make")}

# The scenes: each a small place of its own, never picked from a title, only asked for.
SCENES = ("house", "sheet", "road", "prism", "lawn", "rosette")

# A house style is a whole look the lab has settled on: one motif, and brass on slate unless a family is named.
STYLES = {"waves": ("waves", "a front door: a sun held by an open circle, waves drawing in beneath it"),
          "seed": ("seed", "a beginning: thin threads leave one point and find each other")}


# ---------------------------------------------------------------- the picture
def build(title, subtitle, tone, motif, count=None, seed=None, kicker=None):
    rng = random.Random(int(hashlib.sha256((seed or title).encode()).hexdigest(), 16))
    marks, sentence = MOTIFS[motif][0](tone, rng, count)
    tsize, tlines = fit_title(title)
    ssize, slines = fit_subtitle(subtitle) if subtitle else (0, [])  # --subtitle "" is a banner that says only its name

    # vertically centre the words over the card, above the rail
    block = (22 if kicker else 0) + tsize * 1.12 * len(tlines) + (12 + ssize * 1.34 * len(slines) if slines else 0)
    y = (H - RAIL - block) / 2
    words = [f'<g font-family="{FONT}">']
    if kicker:
        y += 14
        words.append(f'<text x="{TEXT_X}" y="{y:.1f}" fill="#{tone.kicker}" font-size="15" font-weight="700" letter-spacing=".6">{escape(kicker)}</text>')
        y += 8
    for ln in tlines:
        y += tsize * 1.12
        words.append(f'<text x="{TEXT_X}" y="{y - tsize * .16:.1f}" fill="#{tone.title}" font-size="{tsize}" font-weight="700" letter-spacing="-.5">{escape(ln)}</text>')
    y += 8
    for ln in slines:
        y += ssize * 1.34
        words.append(f'<text x="{TEXT_X}" y="{y - ssize * .2:.1f}" fill="#{tone.sub}" font-size="{ssize}">{escape(ln)}</text>')
    words.append("</g>")

    stops = tone.hues or (tone.mid, tone.line, tone.hi)
    stop_marks = "".join(f'<stop offset="{i / (len(stops) - 1):.2f}" stop-color="#{legible(c, tone.ground_a, 2.4)}"/>' for i, c in enumerate(stops))
    rail_shades = tone.hues or (tone.deep, tone.mid, tone.primary, tone.tint)
    seg = W / len(rail_shades)
    rail = "".join(f'<rect x="{i * seg:.1f}" y="{H - RAIL}" width="{seg + .5:.1f}" height="{RAIL}" fill="#{c}"/>' for i, c in enumerate(rail_shades))
    desc = (f"{subtitle + ' ' if subtitle else ''}The picture: {sentence}. With reduced motion, the finished picture shows at once.")

    body = "\n    ".join(re.sub(r'(fill|stroke)="([0-9a-f]{6})"', r'\1="#\2"', m) for m in marks)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
  <title id="t">{escape(title)}</title>
  <desc id="d">{escape(desc)}</desc>
  <style>
    /* Motion only for readers who have not asked for less. Outside this block everything is in its finished state. */
    @media (prefers-reduced-motion: no-preference) {{
      .draw {{ stroke-dasharray: 100; animation: draw 2.6s cubic-bezier(.4,0,.2,1) both; }}
      .arrive {{ animation: arrive .5s ease-out both; }}
      .breathe {{ transform-box: fill-box; transform-origin: center; animation: breathe 8s steps(48) 3s infinite; }}
      .halo {{ transform-box: fill-box; transform-origin: center; animation: halo 5s steps(60) 3.6s infinite; }}
    }}
    @keyframes draw {{ from {{ stroke-dashoffset: 100 }} to {{ stroke-dashoffset: 0 }} }}
    @keyframes arrive {{ from {{ opacity: 0 }} to {{ opacity: 1 }} }}
    @keyframes breathe {{ 0%, 100% {{ transform: scale(1) }} 50% {{ transform: scale(1.07) }} }}
    @keyframes halo {{ 0% {{ opacity: .55; transform: scale(1) }} 70%, 100% {{ opacity: 0; transform: scale(2.1) }} }}
    .halo {{ opacity: 0 }}
  </style>
  <defs>
    <linearGradient id="ground" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#{tone.ground_a}"/><stop offset="1" stop-color="#{tone.ground_b}"/></linearGradient>
    <linearGradient id="line" gradientUnits="userSpaceOnUse" x1="{ZONE[0]}" y1="0" x2="{ZONE[2]}" y2="0">{stop_marks}</linearGradient>
    <linearGradient id="fade" gradientUnits="userSpaceOnUse" x1="620" y1="0" x2="{W}" y2="0"><stop offset="0" stop-color="#{tone.line}" stop-opacity="0"/><stop offset=".35" stop-color="#{tone.line}"/><stop offset="1" stop-color="#{tone.hi}"/></linearGradient>
    <clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath>{tone.ember_defs}
  </defs>
  <g clip-path="url(#card)">
    <!-- an opaque ground: the same picture on GitHub's light and dark themes -->
    <rect width="{W}" height="{H}" fill="url(#ground)"/>{tone.ember_rect}
    {body}
    {rail}
    {"".join(words)}
  </g>
</svg>
"""


# ---------------------------------------------------------------- playing again
NUMBERS = ("", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten")
TIME = r"-?(?:\d+\.?\d*|\.\d+)m?s"


def seconds(token):
    return float(token[:-2]) / 1000 if token.endswith("ms") else float(token[:-1])


def every_words(every):
    m = every / 60
    if m == int(m) and 1 <= m <= 10:
        return "every minute" if m == 1 else f"every {NUMBERS[int(m)]} minutes"
    return f"every {every:g} seconds"


def again(svg, every, rewind=.8):
    """The opening plays again by itself every `every` seconds, by CSS alone (a README allows no script and no button).
    Each animation that finishes (no `infinite`) becomes a cycle as long as `every`: it plays as before, holds its finished
    state through a long rest, and in its last moments winds back to where it began, so the next cycle starts it afresh.
    Every mark keeps its own delay, so the replay runs in the opening's own order, each mark winding back just before its
    turn. Loops that already run forever are left alone. All of it stays inside the reduced-motion block: a reader who
    asked for less still sees the finished picture at once, and nothing repeats. An animation that starts without
    filling backwards (a flash) is not wound back: it simply happens again."""
    if "-again-" in svg:
        sys.exit("make-banner: this banner already plays again")
    if re.search(r"style=\"[^\"]*animation-(?:duration|name|iteration-count)", svg):
        sys.exit("make-banner: an element sets its own animation duration or name inline, so it cannot be made to play again")
    frames = {m.group(1): m.group(2) for m in re.finditer(r"@keyframes\s+([\w-]+)\s*\{((?:\s*[^{}]+\{[^{}]*\})*)\s*\}", svg)}
    made = {}

    def cycle(name, dur, fill):
        key = f"{name}-again-{round(dur * 1000)}" + ("" if fill == "both" else "-f")
        if key in made:
            return key
        k, steps = dur / every, []
        for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", frames[name]):
            for s in sel.split(","):
                s = s.strip()
                o = 0.0 if s == "from" else 100.0 if s == "to" else float(s.rstrip("%"))
                steps.append((o, body.strip()))
        steps.sort(key=lambda x: x[0])
        start, end = steps[0][1], steps[-1][1]
        last = [f"{max(100 - rewind / every * 100, steps[-1][0] * k):.4g}% {{ {end} }}", f"100% {{ {start} }}"] if fill == "both" \
            else [f"100% {{ {end} }}"]
        made[key] = (f"@keyframes {key} {{ " + " ".join(f"{o * k:.4g}% {{ {b} }}" for o, b in steps) + " " + " ".join(last) + " }")
        return key

    def one(spec):
        toks = re.findall(r"[\w.-]+\([^)]*\)|\S+", spec.strip())
        times = [x for x in toks if re.fullmatch(TIME, x)]
        names = [x for x in toks if x in frames]
        rest = [x for x in toks if x not in times and x not in names]
        if "infinite" in rest or len(names) != 1 or not times or any(re.fullmatch(r"\d*\.?\d+", x) and float(x) != 1 for x in rest) \
                or set(rest) & {"reverse", "alternate", "alternate-reverse", "paused"}:
            return spec  # a loop, or something this script did not write: left as it is
        fill = next((x for x in rest if x in ("both", "forwards", "backwards", "none")), "none")
        timing = [x for x in rest if x not in ("both", "forwards", "backwards", "none", "normal", "running", "1")]
        if fill not in ("both", "forwards"):
            return spec
        wait = f" {times[1]}" if len(times) > 1 else ""
        return f"{cycle(names[0], seconds(times[0]), fill)} {every:g}s {' '.join(timing) or 'ease'}{wait} infinite {fill}"

    def rule(m):
        return m.group(1) + ", ".join(one(s) for s in re.split(r",(?![^()]*\))", m.group(2)))

    def block(m):
        return re.sub(r"(animation:\s*)([^;}]+)", rule, m.group(0))
    nopref = r"@media\s*\(\s*prefers-reduced-motion\s*:\s*no-preference\s*\)\s*\{(?:[^{}]|\{[^{}]*\})*\}"
    reduce = r"(@media\s*\(\s*prefers-reduced-motion\s*:\s*reduce\s*\)\s*\{(?:[^{}]|\{[^{}]*\})*\})"
    if re.search(nopref, svg):
        out = re.sub(nopref, block, svg)
    elif re.search(r"prefers-reduced-motion\s*:\s*reduce\s*\)\s*\{[^{}]*\{[^{}]*animation\s*:\s*none\s*!\s*important", svg):
        # a banner drawn by hand may instead stop every animation in a reduce block: then every other one may repeat
        def style(m):
            parts = re.split(reduce, m.group(2))
            return m.group(1) + "".join(x if re.match(reduce, x) else re.sub(r"(animation:\s*)([^;}]+)", rule, x) for x in parts) + "</style>"
        out = re.sub(r"(<style[^>]*>)(.*?)</style>", style, svg, flags=re.S)
    else:
        sys.exit("make-banner: no reduced-motion block to keep the repeat inside, so it is not added")
    if not made:
        sys.exit("make-banner: nothing here finishes, so there is nothing to play again (every motion already loops)")
    out = out.replace("</style>", "\n    " + "\n    ".join(made.values()) + "\n  </style>", 1)
    said = f" It plays again by itself {every_words(every)}."
    if " With reduced motion, the finished picture shows at once." in out:
        return out.replace(" With reduced motion, the finished picture shows at once.",
                           f"{said} With reduced motion, the finished picture shows at once and nothing repeats.", 1)
    return out.replace("</desc>", f"{said}</desc>", 1)


# ---------------------------------------------------------------- checks
def lint_svg(text):
    """Returns (refusals, warnings). A banner made by hand is held to the same rules as one made here."""
    bad, warn = [], []
    try:
        ET.fromstring(text)
    except ET.ParseError as e:
        return [f"not well-formed XML: {e}"], []
    if re.search(r"<(script|foreignObject|iframe|embed|object)\b", text, re.I):
        bad.append("carries something that can run or embed (script, foreignObject, iframe, embed, object)")
    if re.search(r"\son\w+\s*=", text, re.I):
        bad.append("has an event handler attribute")
    # A picture baked into the file is fine, and a fair way to have a glow without a filter. Only reaching out is refused.
    inside = re.sub(r"""(?:xlink:)?href\s*=\s*['"]data:image/(?:png|jpeg|webp|gif);base64,[^'"]*['"]""", "", text, flags=re.I)
    if re.search(r"@import|url\(\s*['\"]?https?:", inside, re.I):
        bad.append("loads something from outside the file; an SVG in an <img> cannot")
    if re.search(r"(?:xlink:)?href\s*=\s*['\"](?!#)", inside, re.I):
        bad.append("links outside the file")
    if re.search(r"<(animate|animateTransform|animateMotion|set)\b", text):
        bad.append("uses SMIL (<animate>), which ignores prefers-reduced-motion; use CSS animation")
    if re.search(r"<(animate|animateTransform|animateMotion)\b", text):
        pass  # already refused above; "does not move" would be wrong
    elif not re.search(r"animation\s*:", text):
        bad.append("does not move; the standard asks for motion that honours reduced motion")
    elif "prefers-reduced-motion" not in text:
        bad.append("moves without honouring prefers-reduced-motion")
    if not re.search(r"<title\b|aria-label", text):
        bad.append("has no <title> or aria-label")
    # A scene carries its own <style>, so this is looked for and not assumed: what starts an animation sits inside the
    # no-preference block (a banner that instead switches motion off in a "reduce" block is left to its own way).
    outside = re.sub(r"@media\s*\(\s*prefers-reduced-motion\s*:\s*no-preference\s*\)\s*\{(?:[^{}]|\{[^{}]*\})*\}", "", text)
    if "prefers-reduced-motion" in text and not re.search(r"prefers-reduced-motion\s*:\s*reduce", text) and re.search(r"animation\s*:", outside):
        warn.append("starts an animation outside the prefers-reduced-motion block, so it would move for a reader who asked for less")
    if re.search(r"<filter\b|filter\s*:", text):
        warn.append("uses a filter or blur, the most expensive thing an SVG can repaint")
    if len(text.encode()) > 64 * 1024:
        warn.append(f"is {len(text.encode()) // 1024} KB; a banner should stay under 64 KB")
    return bad, warn


def check_svgs(paths):
    failed = 0
    for p in paths:
        if not Path(p).is_file():
            print(f"FAIL  {p}\n      no such file")
            failed += 1
            continue
        bad, warn = lint_svg(Path(p).read_text(encoding="utf-8", errors="replace"))
        print(f"{'ok  ' if not bad else 'FAIL'}  {p}")
        for x in bad:
            print(f"      refuse: {x}")
        for x in warn:
            print(f"      warn:   {x}")
        failed += bool(bad)
    return failed


def prose(text):
    """The page without its fenced code: an example of a banner or an icon is not the page's own."""
    return re.sub(r"^(`{3,}|~{3,})[^\n]*\n.*?^\1[ \t]*$", "", text, flags=re.M | re.S)


def check_readme(path):
    """The standard's checklist, as far as a machine can read it. A person still reads the page."""
    readme = Path(path)
    if not readme.is_file():
        print(f"--- {path}\nFAIL  no such file")
        return 1
    text = prose(readme.read_text(encoding="utf-8", errors="replace"))
    head = "\n".join(text.splitlines()[:40])
    res = []

    def need(ok, label):
        res.append((bool(ok), label))
    srcs = re.findall(r"""(?:src|srcset)=["']([^"']+)["']""", text)
    banners = [s for s in re.findall(r"""(?:src|srcset)=["']([^"']+)["']""", head) if "banner" in s.lower()]
    need(banners, "a banner in the first lines")
    for s in banners:
        f = readme.parent / s
        if s.startswith("http"):
            need(False, f"the banner is a file in the repository, not hot-linked: {s}")
        elif not f.is_file():
            need(False, f"the banner file exists: {s}")
        elif f.suffix == ".svg":
            bad, _ = lint_svg(f.read_text(encoding="utf-8", errors="replace"))
            need(not bad, f"the banner meets the rules: {s}" + (f" ({bad[0]})" if bad else ""))
    need(re.search(r"^# ", text, re.M), "one H1, the name")
    need(re.search(r"you are here", head, re.I), 'a "You are here" line in the header')
    need(len(re.findall(r"img\.shields\.io/badge", text)) >= 2, "at least two badges")
    need(re.search(r"^#+ .*TL;DR", text, re.M | re.I), "a TL;DR heading")
    icons = [s for s in srcs if re.search(r"icons(?:-phosphor)?/", s)]
    local = [s for s in icons if not s.startswith("http")]
    need(len(local) >= 3, f"at least three icons from the repository ({len(local)} found)")
    need(len(local) == len(icons), "no hot-linked icons")
    missing = sorted({s for s in local if not (readme.parent / s).is_file()})
    need(not missing, "every icon file exists" + (f" (missing: {', '.join(missing)})" if missing else ""))
    need(not re.findall(r"""<img(?=[^>]*icons(?:-phosphor)?/)(?![^>]*alt="")[^>]*>""", text), 'every icon has alt="" (the words beside it say the idea)')
    need(re.search(r"^#+ .*suggest", text, re.M | re.I), 'a "Suggest a change" section')
    need(re.search(r"readme-standard:", text), "the readme-standard marker, so a sweep can find what is done")
    print(f"--- {path}")
    for ok, label in res:
        print(f"{'ok  ' if ok else 'FAIL'}  {label}")
    return sum(not ok for ok, _ in res)


def copy_icons(path, family):
    """Copies each icon the README names from this template's set, toned, plus the licence. Maroon takes the Phosphor set."""
    readme = Path(path)
    root = Path(__file__).resolve().parent.parent
    source = root / ("assets/icons-phosphor" if family == "maroon" else "sop-template/repo/assets/icons")
    stroke = ICON_STROKE[family]
    src_list = sorted(set(re.findall(r"""src=["']([^"'\s]*icons(?:-phosphor)?/[\w.-]+\.svg)["']""", prose(readme.read_text(encoding="utf-8")))))
    problems = copied = 0
    folder = None
    for s in src_list:
        if s.startswith("http"):
            print(f"FAIL  hot-linked: {s}")
            problems += 1
            continue
        dest = (readme.parent / s).resolve()
        folder = dest.parent
        if dest.exists():
            continue
        src = source / dest.name
        if not src.is_file():
            print(f"FAIL  {dest.name} is not in this template's set: fetch it as LUCID.md says, then commit it here")
            problems += 1
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(src.read_text(encoding="utf-8").replace('stroke="#7c4dff"', f'stroke="#{stroke}"'), encoding="utf-8")
        copied += 1
    if folder and copied and not (folder / "LICENSE").exists() and (source / "LICENSE").is_file():
        (folder / "LICENSE").write_text((source / "LICENSE").read_text(encoding="utf-8"), encoding="utf-8")
    print(f"icons: {copied} copied (stroke #{stroke}), {len(src_list) - copied - problems} already there, {problems} problems")
    return problems


def main():
    ap = argparse.ArgumentParser(description="A repository's banner, per README-STANDARD.md. See the top of this file.")
    ap.add_argument("--title")
    ap.add_argument("--subtitle")
    ap.add_argument("--kicker", help="small line above the title: whose this is")
    ap.add_argument("--family", help="a TONES.md family or its short name (see --list)")
    ap.add_argument("--palette", help="your own four shades instead of a family: deep,mid,primary,tint (hex, no #)")
    ap.add_argument("--motif", choices=sorted(MOTIFS))
    ap.add_argument("--style", choices=sorted(STYLES),
                    help="a house style: waves for a front door, seed for a beginning; sets the motif, and brass unless --family or --palette says otherwise")
    ap.add_argument("--count", type=int, help="how many stops, threads, waves, sides, stones, candles, blocks or stars (3 to 30; a constellation, to 60)")
    ap.add_argument("--seed", help="geometry seed; defaults to the title")
    ap.add_argument("--accent", help="a lab desk's served organisation, as one hex colour: the kicker and the picture's last mark wear it (path, proposal)")
    ap.add_argument("--labels", help="proposal only: the numbers on the pages, comma-separated (000,001,003); sets how many pages")
    ap.add_argument("--glyph", choices=sorted(GLYPHS), help="proposal only: what the seal says")
    ap.add_argument("--light", help="scenes only: the one small light of another colour, as one hex colour (house: the pilot light; road: the lamps)")
    ap.add_argument("--again", type=float, metavar="SECONDS",
                    help="the opening plays again by itself every SECONDS (60 to 900), with a long rest between; never under reduced motion")
    ap.add_argument("--from", dest="source", metavar="SVG", help="with --again: a banner this script already drew, to make it play again")
    ap.add_argument("--out", help="write here; default is standard output")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--check", nargs="+", metavar="SVG")
    ap.add_argument("--check-readme", nargs="+", metavar="README")
    ap.add_argument("--icons", metavar="README")
    a = ap.parse_args()

    if a.list:
        print("families:", ", ".join(FAMILIES), "(short names:", ", ".join(f"{k}={v}" for k, v in ALIASES.items()) + ")")
        print("styles (the lab's house looks; --style sets the motif, and brass unless a family is named):")
        for k, (_, why) in sorted(STYLES.items()):
            print(f"  {k:<14} {why}")
        print("motifs:")
        for k, (_, why) in sorted(MOTIFS.items()):
            print(f"  {k:<14} {why}")
        return 0
    if a.check:
        return 1 if check_svgs(a.check) else 0
    if a.check_readme:
        return 1 if sum(check_readme(p) for p in a.check_readme) else 0

    if a.again is not None and not 60 <= a.again <= 900:
        ap.error("--again runs from 60 to 900 seconds: a quiet repeat, with a long rest between")
    if a.source:
        if a.again is None:
            ap.error("--from goes with --again")
        before = Path(a.source).read_text(encoding="utf-8")
        svg = again(before, a.again)
        bad, warn = lint_svg(svg)
        warn = [w for w in warn if w not in lint_svg(before)[1] and "KB" not in w or ("KB" in w and len(before.encode()) <= 64 * 1024)]
        if bad or warn:
            sys.exit(f"make-banner: the banner that plays again fails its own check: {bad + warn}")
        if a.out:
            Path(a.out).write_text(svg, encoding="utf-8")
            print(f"{a.out}: plays again {every_words(a.again)}, {len(svg.encode()) / 1024:.1f} KB")
        else:
            sys.stdout.write(svg)
        return 0

    family = ALIASES.get((a.family or "").lower(), (a.family or "").lower())
    if family and family not in FAMILIES:
        ap.error(f"unknown family {a.family!r}; see --list")
    if a.icons:
        return 1 if copy_icons(a.icons, family or "brass") else 0

    if not a.title or a.subtitle is None:
        ap.error('--title and --subtitle are required (--subtitle "" if the banner should say only its name)')
    if a.style and a.motif:
        ap.error("--style sets the motif; give one or the other")
    if a.style and not (family or a.palette):
        family = "brass"  # a house style wears the house's colours unless told otherwise
    if a.palette:
        shades = tuple(x.strip().lstrip("#").lower() for x in a.palette.split(","))
        if len(shades) != 4 or not all(re.fullmatch(r"[0-9a-f]{6}", x) for x in shades):
            ap.error("--palette takes four hex colours: deep,mid,primary,tint")
        tone = Tone(shades)
    elif family:
        tone = Tone(FAMILIES[family], RAINBOW if family == "rainbow" else None, GROUNDS.get(family))
    else:
        ap.error("--family or --palette is required")
    if a.count is not None and not 3 <= a.count <= (60 if a.motif == "constellation" else 30):
        ap.error("--count runs from 3 to 30 (a constellation, to 60)")
    if a.accent:
        accent = a.accent.strip().lstrip("#").lower()
        if not re.fullmatch(r"[0-9a-f]{6}", accent):
            ap.error("--accent takes one hex colour")
        tone.accent = accent
        tone.kicker = legible(accent, tone.ground_a if luminance(tone.ground_a) > luminance(tone.ground_b) else tone.ground_b, 4.5)
    if a.glyph:
        tone.glyph = a.glyph
    if a.light:
        tone.light = a.light.strip().lstrip("#").lower()
        if not re.fullmatch(r"[0-9a-f]{6}", tone.light):
            ap.error("--light takes one hex colour")
    if a.labels:
        tone.labels = [x.strip() for x in a.labels.split(",") if x.strip()]
        if not 1 <= len(tone.labels) <= 8 or not all(re.fullmatch(r"[\w.-]{1,5}", x) for x in tone.labels):
            ap.error("--labels takes one to eight short numbers")
    # Left out, the motif comes from the title. The pick runs over the seven original motifs, so a banner first drawn
    # before the styles existed still comes out the same; seed, chain, unbound, proposal and the scenes are reached only by asking.
    pick = sorted(k for k in MOTIFS if k not in ("seed", "chain", "unbound", "proposal") + SCENES)
    motif = a.motif or (STYLES[a.style][0] if a.style else
                        pick[int(hashlib.sha256((a.seed or a.title).encode()).hexdigest(), 16) % len(pick)])

    svg = build(a.title, a.subtitle, tone, motif, a.count, a.seed, a.kicker)
    if a.again is not None:
        svg = again(svg, a.again)
    bad, warn = lint_svg(svg)
    if bad or warn:
        sys.exit(f"make-banner: this script made a banner its own check refuses: {bad + warn}")
    if a.out:
        out = Path(a.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(svg, encoding="utf-8")
        print(f"{out}: {motif}, {len(svg.encode()) / 1024:.1f} KB")
    else:
        sys.stdout.write(svg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
