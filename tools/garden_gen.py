#!/usr/bin/env python3
"""Build the garden background pictures for SaNa Massage.

Run from the repo root:
  python3 tools/garden_gen.py       -> img/garden.svg     (v1: green trees, hanging lotus vines)
  python3 tools/garden_gen.py v2    -> img/garden-v2.svg  (v2: purple lotus trees, wrapped trunks)
  python3 tools/garden_gen.py all   -> both files

Each picture is 2400 x 1000. The big lotus tree sits on the left, smaller
trees fill the garden, and three hills sit at the bottom.
"""
import math
import os
import random
import sys

SEED = 20261215
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GARDEN_V1 = os.path.join(ROOT, "img", "garden.svg")
GARDEN_V2 = os.path.join(ROOT, "img", "garden-v2.svg")


def n(v):
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def bez(p, t):
    x0, y0, c1x, c1y, c2x, c2y, x3, y3 = p
    m = 1 - t
    return (m**3 * x0 + 3 * m * m * t * c1x + 3 * m * t * t * c2x + t**3 * x3,
            m**3 * y0 + 3 * m * m * t * c1y + 3 * m * t * t * c2y + t**3 * y3)


def bez_ang(p, t):
    x0, y0, c1x, c1y, c2x, c2y, x3, y3 = p
    m = 1 - t
    dx = 3 * m * m * (c1x - x0) + 6 * m * t * (c2x - c1x) + 3 * t * t * (x3 - c2x)
    dy = 3 * m * m * (c1y - y0) + 6 * m * t * (c2y - c1y) + 3 * t * t * (y3 - c2y)
    return math.degrees(math.atan2(dy, dx))


def smooth_path(pts):
    """Catmull-Rom spline through pts, as a cubic bezier path string."""
    d = [f"M{n(pts[0][0])} {n(pts[0][1])}"]
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else pts[i + 1]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d.append(f"C{n(c1[0])} {n(c1[1])} {n(c2[0])} {n(c2[1])} {n(p2[0])} {n(p2[1])}")
    return " ".join(d)


def seg_y(seg, x):
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if bez(seg, mid)[0] < x:
            lo = mid
        else:
            hi = mid
    return bez(seg, (lo + hi) / 2)[1]


def hill_y(segs, x):
    for s in segs:
        if s[0] <= x <= s[6]:
            return seg_y(s, x)
    return segs[-1][7] if x > segs[-1][6] else segs[0][1]


def hill_svg(segs, fill):
    d = [f"M{n(segs[0][0])} 1000 L{n(segs[0][0])} {n(segs[0][1])}"]
    for s in segs:
        d.append(f"C{n(s[2])} {n(s[3])} {n(s[4])} {n(s[5])} {n(s[6])} {n(s[7])}")
    d.append("L2400 1000 Z")
    return f'<path d="{" ".join(d)}" fill="{fill}"/>'


# ---------------------------------------------------------------- defs
DEFS = """<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#f7fbf2"/>
    <stop offset=".5" stop-color="#eef6e2"/>
    <stop offset="1" stop-color="#e4f1d3"/>
  </linearGradient>
  <radialGradient id="sun" cx=".5" cy=".5" r=".5">
    <stop offset="0" stop-color="#fffdf0" stop-opacity=".95"/>
    <stop offset=".55" stop-color="#fdf8de" stop-opacity=".45"/>
    <stop offset="1" stop-color="#fdf8de" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="petal" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#eddaf9"/>
    <stop offset=".5" stop-color="#c9a5ea"/>
    <stop offset="1" stop-color="#9e6fcd"/>
  </linearGradient>
  <linearGradient id="petalBack" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#cfaeee"/>
    <stop offset=".55" stop-color="#a87ad8"/>
    <stop offset="1" stop-color="#7f4db2"/>
  </linearGradient>
  <linearGradient id="trunkBig" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#53743b"/>
    <stop offset=".5" stop-color="#6c8e4e"/>
    <stop offset="1" stop-color="#88a966"/>
  </linearGradient>
  <linearGradient id="trunkMid" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#66844d"/>
    <stop offset=".5" stop-color="#7c995f"/>
    <stop offset="1" stop-color="#93af76"/>
  </linearGradient>
  <linearGradient id="trunkFar" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#8ea678"/>
    <stop offset="1" stop-color="#a9bf92"/>
  </linearGradient>

  <path id="petalShape" d="M0 0 C-18 -22 -26 -60 0 -100 C26 -60 18 -22 0 0 Z"/>
  <path id="vein" d="M0 -10 C-4 -36 -3 -62 0 -84"/>

  <g id="lotus-open">
    <g fill="url(#petalBack)" stroke="#63378f" stroke-width="2.2" stroke-linejoin="round">
      <use href="#petalShape" transform="rotate(-84) scale(.62)"/>
      <use href="#petalShape" transform="rotate(84) scale(.62)"/>
      <use href="#petalShape" transform="rotate(-56) scale(.84)"/>
      <use href="#petalShape" transform="rotate(56) scale(.84)"/>
      <use href="#petalShape" transform="rotate(-29) scale(.96)"/>
      <use href="#petalShape" transform="rotate(29) scale(.96)"/>
    </g>
    <g fill="url(#petal)" stroke="#63378f" stroke-width="2.2" stroke-linejoin="round">
      <use href="#petalShape" transform="rotate(-58) scale(.62)"/>
      <use href="#petalShape" transform="rotate(58) scale(.62)"/>
      <use href="#petalShape" transform="rotate(-16) scale(.80)"/>
      <use href="#petalShape" transform="rotate(16) scale(.80)"/>
    </g>
    <g fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="1.6" stroke-linecap="round">
      <use href="#vein" transform="rotate(-56) scale(.78)"/>
      <use href="#vein" transform="rotate(56) scale(.78)"/>
      <use href="#vein" transform="rotate(-29) scale(.9)"/>
      <use href="#vein" transform="rotate(29) scale(.9)"/>
      <use href="#vein" transform="rotate(-16) scale(.74)"/>
      <use href="#vein" transform="rotate(16) scale(.74)"/>
    </g>
    <g fill="url(#petal)" stroke="#63378f" stroke-width="2.2" stroke-linejoin="round">
      <use href="#petalShape" transform="rotate(-7) scale(.60)"/>
      <use href="#petalShape" transform="rotate(7) scale(.60)"/>
    </g>
    <ellipse cx="0" cy="-30" rx="10" ry="15" fill="#f4de8a" stroke="#96711f" stroke-width="2.2"/>
    <g fill="#b0892c"><circle cx="-4" cy="-25" r="1.8"/><circle cx="4" cy="-27" r="1.8"/><circle cx="0" cy="-35" r="1.8"/></g>
    <g fill="#6f9c48" stroke="#3d6427" stroke-width="1.8" stroke-linejoin="round">
      <path d="M0 2 C-20 0 -34 -8 -44 -22 C-28 -22 -12 -14 0 -2 Z"/>
      <path d="M0 2 C20 0 34 -8 44 -22 C28 -22 12 -14 0 -2 Z"/>
    </g>
  </g>

  <g id="lotus-half">
    <g fill="url(#petalBack)" stroke="#63378f" stroke-width="2.2" stroke-linejoin="round">
      <use href="#petalShape" transform="rotate(-40) scale(.72)"/>
      <use href="#petalShape" transform="rotate(40) scale(.72)"/>
      <use href="#petalShape" transform="rotate(-20) scale(.90)"/>
      <use href="#petalShape" transform="rotate(20) scale(.90)"/>
    </g>
    <g fill="url(#petal)" stroke="#63378f" stroke-width="2.2" stroke-linejoin="round">
      <use href="#petalShape" transform="scale(.98)"/>
    </g>
    <g fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="1.6" stroke-linecap="round">
      <use href="#vein" transform="rotate(-40) scale(.66)"/>
      <use href="#vein" transform="rotate(40) scale(.66)"/>
      <use href="#vein" transform="rotate(-20) scale(.82)"/>
      <use href="#vein" transform="rotate(20) scale(.82)"/>
      <use href="#vein" transform="scale(.88)"/>
    </g>
    <g fill="#6f9c48" stroke="#3d6427" stroke-width="1.8" stroke-linejoin="round">
      <path d="M0 2 C-20 0 -34 -8 -44 -22 C-28 -22 -12 -14 0 -2 Z"/>
      <path d="M0 2 C20 0 34 -8 44 -22 C28 -22 12 -14 0 -2 Z"/>
    </g>
  </g>

  <g id="lotus-bell">
    <g transform="rotate(180)">
      <g fill="url(#petalBack)" stroke="#63378f" stroke-width="2.2" stroke-linejoin="round">
        <use href="#petalShape" transform="rotate(-50) scale(.70)"/>
        <use href="#petalShape" transform="rotate(50) scale(.70)"/>
        <use href="#petalShape" transform="rotate(-25) scale(.88)"/>
        <use href="#petalShape" transform="rotate(25) scale(.88)"/>
      </g>
      <g fill="url(#petal)" stroke="#63378f" stroke-width="2.2" stroke-linejoin="round">
        <use href="#petalShape" transform="rotate(-8) scale(.74)"/>
        <use href="#petalShape" transform="rotate(8) scale(.74)"/>
      </g>
      <g fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="1.6" stroke-linecap="round">
        <use href="#vein" transform="rotate(-25) scale(.8)"/>
        <use href="#vein" transform="rotate(25) scale(.8)"/>
        <use href="#vein" transform="rotate(-8) scale(.64)"/>
        <use href="#vein" transform="rotate(8) scale(.64)"/>
      </g>
      <path d="M0 2 C-22 4 -38 -2 -50 -14 C-34 -14 -14 -8 0 -2 Z" fill="#6f9c48" stroke="#3d6427" stroke-width="1.8" stroke-linejoin="round"/>
      <path d="M0 2 C22 4 38 -2 50 -14 C34 -14 14 -8 0 -2 Z" fill="#6f9c48" stroke="#3d6427" stroke-width="1.8" stroke-linejoin="round"/>
    </g>
  </g>

  <g id="lotus-bud">
    <g fill="#6f9c48" stroke="#3d6427" stroke-width="1.8" stroke-linejoin="round">
      <path d="M0 0 C-16 -6 -28 -20 -32 -38 C-18 -30 -8 -16 0 -4 Z"/>
      <path d="M0 0 C16 -6 28 -20 32 -38 C18 -30 8 -16 0 -4 Z"/>
    </g>
    <path d="M0 0 C-22 -26 -24 -70 0 -108 C24 -70 22 -26 0 0 Z" fill="url(#petalBack)" stroke="#63378f" stroke-width="2.4" stroke-linejoin="round"/>
    <path d="M0 -2 C-12 -28 -12 -64 0 -98 C12 -64 12 -28 0 -2 Z" fill="url(#petal)" stroke="#63378f" stroke-width="2" stroke-linejoin="round"/>
    <path d="M0 -8 L0 -88" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="1.6" stroke-linecap="round"/>
  </g>

  <g id="leaf">
    <path d="M0 0 C14 -11 34 -11 48 0 C34 11 14 11 0 0 Z" fill="#7fb050" stroke="#3d6821" stroke-width="1.6"/>
    <path d="M5 0 L40 0" fill="none" stroke="#3d6821" stroke-width="1.2" opacity=".65"/>
  </g>

  <g id="grass">
    <path d="M0 0 C-3 -12 -9 -20 -14 -27 C-6 -21 -2 -11 0 0 Z" fill="#6c9a48"/>
    <path d="M0 0 C-1 -14 3 -25 9 -34 C7 -22 3 -12 0 0 Z" fill="#7aa854"/>
    <path d="M0 0 C4 -10 11 -17 19 -21 C12 -13 6 -7 0 0 Z" fill="#6c9a48"/>
  </g>
</defs>"""

# Extra pieces for version 2: brown trunks, a purple bloom over the trunk,
# and a bigger grass tuft for the tree bases.
DEFS_V2 = """
  <linearGradient id="trunkBigB" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#4a2c17"/>
    <stop offset=".5" stop-color="#6e4524"/>
    <stop offset="1" stop-color="#8e5f36"/>
  </linearGradient>
  <linearGradient id="trunkMidB" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#56371e"/>
    <stop offset=".5" stop-color="#77502c"/>
    <stop offset="1" stop-color="#96683f"/>
  </linearGradient>
  <linearGradient id="trunkFarB" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#8f7861"/>
    <stop offset="1" stop-color="#b39a80"/>
  </linearGradient>
  <linearGradient id="trunkBloom" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#8a5cbd" stop-opacity="0"/>
    <stop offset=".55" stop-color="#8a5cbd" stop-opacity=".16"/>
    <stop offset="1" stop-color="#9b6fd0" stop-opacity=".42"/>
  </linearGradient>
  <g id="grass2">
    <path d="M0 0 C-4 -16 -14 -30 -24 -40 C-10 -32 -3 -16 0 0 Z" fill="#4f7d31"/>
    <path d="M0 0 C-2 -20 -8 -38 -14 -52 C-4 -36 0 -18 0 0 Z" fill="#5f8f3c"/>
    <path d="M0 0 C0 -22 4 -42 10 -56 C10 -38 5 -18 0 0 Z" fill="#6fa046"/>
    <path d="M0 0 C4 -18 14 -34 26 -44 C16 -30 7 -14 0 0 Z" fill="#5f8f3c"/>
    <path d="M0 0 C8 -12 20 -22 34 -28 C22 -16 10 -6 0 0 Z" fill="#4f7d31"/>
    <path d="M0 0 C-6 -10 -16 -18 -28 -24 C-16 -14 -7 -5 0 0 Z" fill="#5b8a39"/>
  </g>"""

# ---------------------------------------------------------------- crown
CROWN = [
    (-0.70, 0.10, 0.40, 0.34),
    (-0.34, 0.26, 0.44, 0.35),
    (0.04, 0.28, 0.46, 0.35),
    (0.42, 0.24, 0.43, 0.34),
    (0.74, 0.08, 0.38, 0.32),
    (0.50, -0.26, 0.42, 0.36),
    (0.08, -0.44, 0.45, 0.37),
    (-0.38, -0.30, 0.42, 0.36),
    (-0.08, -0.08, 0.56, 0.45),
    (0.28, -0.06, 0.50, 0.40),
    (-0.60, -0.14, 0.34, 0.30),
]
DEEP = [(-0.55, 0.42, 0.36, 0.20), (-0.05, 0.46, 0.40, 0.20), (0.45, 0.40, 0.36, 0.19)]
LIGHT = [(-0.42, -0.32, 0.30, 0.24), (-0.06, -0.50, 0.30, 0.22), (0.28, -0.38, 0.26, 0.22),
         (-0.66, -0.02, 0.20, 0.16), (0.06, -0.14, 0.22, 0.18)]
SPECK_V1 = (("#56823c", ".30"), ("#b9de9a", ".55"))
SPECK_V2 = (("#e6d2f7", ".65"), ("#7d52b0", ".38"), ("#b9de9a", ".40"))


def crown(cx, cy, halfw, halfh, tones, rng, speckles=14, spec=SPECK_V1):
    back, mid, light, deep = tones
    o = ["<g>"]
    o.append(f'<g fill="{deep}">')
    for bx, by, rx, ry in DEEP:
        o.append(f'<ellipse cx="{n(cx+bx*halfw)}" cy="{n(cy+by*halfh)}" rx="{n(rx*halfw)}" ry="{n(ry*halfh)}"/>')
    o.append("</g>")
    o.append(f'<g fill="{back}">')
    for bx, by, rx, ry in CROWN:
        o.append(f'<ellipse cx="{n(cx+bx*halfw)}" cy="{n(cy+by*halfh)}" rx="{n(rx*halfw)}" ry="{n(ry*halfh)}"/>')
    o.append("</g>")
    o.append(f'<g fill="{mid}">')
    for bx, by, rx, ry in CROWN[:9]:
        o.append(f'<ellipse cx="{n(cx+(bx-0.03)*halfw)}" cy="{n(cy+(by-0.11)*halfh)}" rx="{n(rx*halfw*0.80)}" ry="{n(ry*halfh*0.80)}"/>')
    o.append("</g>")
    o.append(f'<g fill="{light}">')
    for bx, by, rx, ry in LIGHT:
        o.append(f'<ellipse cx="{n(cx+(bx-0.06)*halfw)}" cy="{n(cy+(by-0.06)*halfh)}" rx="{n(rx*halfw)}" ry="{n(ry*halfh)}"/>')
    o.append("</g>")
    for i in range(speckles):
        a = rng.uniform(0, 2 * math.pi)
        rr = math.sqrt(rng.random()) * 0.78
        x = cx + math.cos(a) * rr * halfw * 0.92
        y = cy + math.sin(a) * rr * halfh * 0.82
        rx = halfw * rng.uniform(0.05, 0.10)
        ry = rx * 0.55
        col, op = spec[i % len(spec)]
        o.append(f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(rx)}" ry="{n(ry)}" fill="{col}" fill-opacity="{op}" transform="rotate({n(rng.uniform(-30,30))} {n(x)} {n(y)})"/>')
    o.append("</g>")
    return "\n".join(o)


# ---------------------------------------------------------------- trunk
def trunk_svg(xb, yb, xt, yt, wb, wt, grad, rng, bark=4,
              stroke="#47612f", bark_col="#44602e", bloom=None):
    h = yb - yt
    fw = wb * 0.45 + 10
    d = (
        f"M{n(xt-wt)} {n(yt)} "
        f"C{n(xt-wt-8)} {n(yt+h*0.35)} {n(xb-wb+6)} {n(yb-h*0.25)} {n(xb-wb)} {n(yb-22)} "
        f"C{n(xb-wb-8)} {n(yb-6)} {n(xb-wb-fw*0.7)} {n(yb+8)} {n(xb-wb-fw)} {n(yb+22)} "
        f"L{n(xb+wb+fw)} {n(yb+22)} "
        f"C{n(xb+wb+fw*0.7)} {n(yb+8)} {n(xb+wb+8)} {n(yb-6)} {n(xb+wb)} {n(yb-22)} "
        f"C{n(xb+wb-6)} {n(yb-h*0.25)} {n(xt+wt+8)} {n(yt+h*0.35)} {n(xt+wt)} {n(yt)} Z"
    )
    o = [f'<path d="{d}" fill="{grad}" stroke="{stroke}" stroke-width="2.6" stroke-linejoin="round"/>']
    if bloom:
        o.append(f'<path d="{d}" fill="{bloom}"/>')
    for i in range(bark):
        frac = 0.22 + i * (0.56 / max(1, bark - 1)) + rng.uniform(-0.03, 0.03)
        frac = min(frac, 0.9)
        y = yt + h * frac
        w = wt + (wb - wt) * frac
        x = xb - w * 0.32 + rng.uniform(-w * 0.15, w * 0.15)
        ln = h * rng.uniform(0.08, 0.13)
        o.append(f'<path d="M{n(x)} {n(y)} Q{n(x+5)} {n(y+ln*0.5)} {n(x+2)} {n(y+ln)}" fill="none" stroke="{bark_col}" stroke-opacity=".5" stroke-width="2.4" stroke-linecap="round"/>')
    return "\n".join(o)


def branch(x0, y0, x1, y1, bend, w, col="#5d7d44"):
    cx = (x0 + x1) / 2 + bend
    cy = (y0 + y1) / 2
    return f'<path d="M{n(x0)} {n(y0)} Q{n(cx)} {n(cy)} {n(x1)} {n(y1)}" fill="none" stroke="{col}" stroke-width="{n(w)}" stroke-linecap="round"/>'


def trunk_edges(xb, yb, xt, yt, wb, wt):
    """The two side curves of the trunk, top (u=0) to root flare (u=1)."""
    h = yb - yt
    left = (xt - wt, yt, xt - wt - 8, yt + h * 0.35, xb - wb + 6, yb - h * 0.25, xb - wb, yb - 22)
    right = (xt + wt, yt, xt + wt + 8, yt + h * 0.35, xb + wb - 6, yb - h * 0.25, xb + wb, yb - 22)
    return left, right


def trunk_wrap(xb, yb, xt, yt, wb, wt, rng, turns=3.0, scale=1.0, nflowers=3,
               pool=("open", "half", "bell", "bud"), sw=None, f0=0.06, f1=0.90):
    """Lotus vine coiled up the trunk. Returns (path behind trunk, front parts)."""
    left, right = trunk_edges(xb, yb, xt, yt, wb, wt)
    sw = sw if sw is not None else 4.6 * scale
    total = turns * 2 * math.pi
    steps = max(24, int(turns * 34))
    pts = []
    for i in range(steps + 1):
        th = total * i / steps
        s = f0 + (f1 - f0) * i / steps
        u = 1 - s
        lx, ly = bez(left, u)
        rx, ry = bez(right, u)
        cx = (lx + rx) / 2
        w = (rx - lx) / 2
        y = (ly + ry) / 2 + w * 0.5 * math.sin(th)
        x = cx + (w + sw * 0.25) * math.cos(th)
        pts.append((x, y, math.sin(th), cx))
    d_all = smooth_path([(p[0], p[1]) for p in pts])
    o_back = (f'<path d="{d_all}" fill="none" stroke="#4a7a28" stroke-width="{n(sw)}" '
              f'stroke-linecap="round" stroke-linejoin="round"/>')
    runs = []
    run = []
    for p in pts:
        if p[2] >= 0:
            run.append(p)
        elif run:
            runs.append(run)
            run = []
    if run:
        runs.append(run)
    front_pts = [p for p in pts if p[2] >= 0]
    fl_idx = []
    if nflowers and front_pts:
        for j in range(nflowers):
            t = (j + 0.5) / nflowers + rng.uniform(-0.22, 0.22) / max(1, nflowers)
            t = min(0.97, max(0.04, t))
            fl_idx.append(int(t * (len(front_pts) - 1)))
    o_front = []
    for run in runs:
        if len(run) < 2:
            continue
        o_front.append(f'<path d="{smooth_path([(p[0], p[1]) for p in run])}" fill="none" stroke="#4a7a28" '
                       f'stroke-width="{n(sw)}" stroke-linecap="round" stroke-linejoin="round"/>')
        for q in (0.28, 0.72):
            idx = int(q * (len(run) - 1)) + rng.randint(-1, 1)
            idx = max(0, min(len(run) - 1, idx))
            p = run[idx]
            if p[2] < 0.25:
                continue
            side = 1 if p[0] >= p[3] else -1
            ang = (-62 if side > 0 else -118) + rng.uniform(-10, 10)
            ls = rng.uniform(0.56, 0.76) * scale
            o_front.append(f'<use href="#leaf" transform="translate({n(p[0])} {n(p[1])}) rotate({n(ang)}) scale({n(ls)})"/>')
    for idx in fl_idx:
        p = front_pts[idx]
        side = 1 if p[0] >= p[3] else -1
        shape = pool[rng.randrange(len(pool))]
        ang = side * rng.uniform(24, 44) + rng.uniform(-8, 8)
        s = rng.uniform(0.62, 0.84) * scale
        o_front.append(f'<use href="#lotus-{shape}" transform="translate({n(p[0])} {n(p[1])}) rotate({n(ang)}) scale({n(s)})"/>')
    return o_back, "\n".join(o_front)


def base_grass_clump(cx, base, wb, rng, scale=1.0, ground="#84b05d"):
    """A thick band of grass that hides the root flare of a tree."""
    fw = wb * 0.45 + 10
    span = wb + fw + 18
    k = 0.66 + 0.5 * scale
    o = ["<g>"]
    # low mound in the ground colour hides the flare bottom behind the blades
    o.append(f'<ellipse cx="{n(cx)}" cy="{n(base + 14)}" rx="{n(span * 0.94)}" ry="{n(15 + 8 * scale)}" fill="{ground}"/>')
    tufts = []
    for i in range(int(14 + 12 * scale)):
        dx = rng.uniform(-1, 1)
        x = cx + dx * span
        y = base + rng.uniform(2, 18) - abs(dx) * 4
        s = rng.uniform(0.85, 1.45) * k
        tufts.append((y, x, s, False))
    for i in range(int(18 + 16 * scale)):
        dx = rng.uniform(-1, 1)
        x = cx + dx * (span + 8)
        y = base + rng.uniform(17, 34)
        s = rng.uniform(0.65, 1.15) * k
        tufts.append((y, x, s, i % 2 == 0))
    tufts.sort()
    for y, x, s, big in tufts:
        flip = -1 if rng.random() < 0.5 else 1
        r = rng.uniform(-10, 10)
        if big:
            o.append(f'<use href="#grass2" transform="translate({n(x)} {n(y)}) rotate({n(r)}) scale({n(flip*s)})"/>')
        else:
            o.append(f'<use href="#grass" transform="translate({n(x)} {n(y)}) rotate({n(r)}) scale({n(flip*s*1.25)} {n(s*1.25)})"/>')
    o.append("</g>")
    return "\n".join(o)


def crown_blooms(cx, cy, halfw, halfh, rng, count, size, pool, where="front"):
    """Lotus flowers growing straight out of the crown."""
    o = []
    for i in range(count):
        if where == "back":
            a = rng.uniform(math.pi * 1.04, math.pi * 1.96)
            rr = rng.uniform(0.66, 1.0)
        else:
            a = rng.uniform(0, 2 * math.pi)
            rr = math.sqrt(rng.uniform(0.03, 0.74))
        x = cx + math.cos(a) * rr * halfw * 0.84
        y = cy + math.sin(a) * rr * halfh * 0.80
        shape = pool[(i * 2 + rng.randint(0, 1)) % len(pool)]
        s = size * rng.uniform(0.74, 1.08)
        rot = rng.uniform(-24, 24)
        o.append(f'<use href="#lotus-{shape}" transform="translate({n(x)} {n(y)}) rotate({n(rot)}) scale({n(s)})"/>')
    return "\n".join(o)


# ---------------------------------------------------------------- hanging vines (v1)
def vine(x0, y0, length, drift, curve, flowers, leaves, scale=1.0):
    p = (x0, y0,
         x0 + drift * 0.45 + curve, y0 + length * 0.34,
         x0 + drift * 0.9 - curve, y0 + length * 0.68,
         x0 + drift, y0 + length)
    o = [f'<path d="M{n(p[0])} {n(p[1])} C{n(p[2])} {n(p[3])} {n(p[4])} {n(p[5])} {n(p[6])} {n(p[7])}" fill="none" stroke="#4a7a28" stroke-width="{n(4.2*scale)}" stroke-linecap="round"/>']
    for t, rot, s in leaves:
        x, y = bez(p, t)
        a = bez_ang(p, t) + rot
        o.append(f'<use href="#leaf" transform="translate({n(x)} {n(y)}) rotate({n(a)}) scale({n(s*scale)})"/>')
    for t, shape, rot, s in flowers:
        x, y = bez(p, t)
        a = bez_ang(p, t) + 90 + rot
        o.append(f'<use href="#lotus-{shape}" transform="translate({n(x)} {n(y)}) rotate({n(a)}) scale({n(s*scale)})"/>')
    return "\n".join(o)


def leaves_for(ts, rng, side=1, s=(0.62, 0.86)):
    o = []
    for t in ts:
        o.append((t, side * (58 + rng.uniform(-8, 8)), rng.uniform(*s)))
        side = -side
    return o


def free_leaves(flower_ts, rng, side=1):
    base = [0.12, 0.26, 0.42, 0.58, 0.74, 0.9]
    ts = [t for t in base if all(abs(t - x) > 0.07 for x in flower_ts)][:5]
    return leaves_for(ts, rng, side=side)


def auto_vines(cx, base, base_y, halfh, halfw, scale, rng, count, pool):
    o = []
    for i in range(count):
        f = -0.68 + 1.36 * (i + 0.5) / count + rng.uniform(-0.05, 0.05)
        x0 = cx + f * halfw
        y0 = base_y + rng.uniform(-0.08, 0.14) * halfh
        room = base - y0
        L = rng.uniform(0.58, 0.84) * room
        drift = f * halfw * 0.16 + rng.uniform(-0.12, 0.12) * halfw
        curve = rng.choice([-1, 1]) * rng.uniform(9, 15) * (0.5 + scale)
        nfl = rng.randint(2, 3)
        ts = sorted(rng.uniform(0.38, 0.98) for _ in range(nfl))
        fl = []
        for j, t in enumerate(ts):
            shape = pool[(i + j) % len(pool)]
            fl.append((t, shape, rng.uniform(-16, 16), rng.uniform(0.82, 1.02)))
        o.append(vine(x0, y0, L, drift, curve, fl, free_leaves(ts, rng, side=1 if i % 2 else -1), scale=scale))
    return o


def tree(cx, base, top, halfw, halfh, tones, grad, rng, scale=0.6, nvines=3,
         pool=("open", "half", "bell", "bud"), speckles=12):
    cy = top + halfh
    o = []
    xt = cx + rng.uniform(-5, 5)
    yt = cy + 0.34 * halfh
    wb = max(9, halfw * 0.155)
    wt = max(5, halfw * 0.07)
    o.append(trunk_svg(cx, base, xt, yt, wb, wt, grad, rng))
    if nvines:
        o.extend(auto_vines(cx, base, cy, halfh, halfw, scale, rng, nvines, pool))
    o.append(crown(cx, cy, halfw, halfh, tones, rng, speckles))
    return "\n".join(o)


# ---------------------------------------------------------------- v2 tree
POOL_P = ("open", "half", "bell", "bud", "open", "half")


def tree_v2(cx, base, top, halfw, halfh, tones, grad, rng, scale=0.6,
            turns=3.0, wrap_flowers=3, nbloom=None, speckles=12, base_grass=True):
    cy = top + halfh
    o = []
    xt = cx + rng.uniform(-5, 5)
    yt = cy + 0.34 * halfh
    wb = max(9, halfw * 0.155)
    wt = max(5, halfw * 0.07)
    wrap_back, wrap_front = trunk_wrap(cx, base, xt, yt, wb, wt, rng, turns=turns,
                                       scale=scale, nflowers=wrap_flowers, pool=POOL_P)
    o.append(wrap_back)
    o.append(trunk_svg(cx, base, xt, yt, wb, wt, grad, rng, stroke="#3a2212",
                       bark_col="#3a2110", bloom="url(#trunkBloom)"))
    o.append(wrap_front)
    if base_grass:
        o.append(base_grass_clump(cx, base, wb, rng, scale=scale))
    nb = nbloom if nbloom is not None else max(5, int(round(halfw / 15)))
    nback = max(1, nb // 3)
    bsize = max(0.24, halfw / 350.0)
    o.append(crown_blooms(cx, cy, halfw, halfh, rng, nback, bsize, ("bud", "half", "open"), where="back"))
    o.append(crown(cx, cy, halfw, halfh, tones, rng, speckles, spec=SPECK_V2))
    o.append(crown_blooms(cx, cy, halfw, halfh, rng, nb - nback, bsize, POOL_P, where="front"))
    return "\n".join(o)


def far_tree(cx, base, h, r, rng, col="#c8ddb2", col2="#b4cfa0", trunk="#a9c396"):
    cy = base - h + r * 0.9
    o = [f'<path d="M{n(cx-3)} {n(base)} L{n(cx-2)} {n(cy)} L{n(cx+2)} {n(cy)} L{n(cx+3)} {n(base)} Z" fill="{trunk}"/>']
    for dx, dy, rx, ry in [(-0.6, 0.2, 0.55, 0.45), (0.55, 0.22, 0.52, 0.44), (-0.1, -0.35, 0.6, 0.52), (0.08, 0.02, 0.66, 0.54)]:
        o.append(f'<ellipse cx="{n(cx+dx*r)}" cy="{n(cy+dy*r)}" rx="{n(rx*r)}" ry="{n(ry*r)}" fill="{col}"/>')
    for dx, dy, rx, ry in [(-0.35, -0.32, 0.34, 0.3), (0.05, -0.1, 0.3, 0.26)]:
        o.append(f'<ellipse cx="{n(cx+dx*r)}" cy="{n(cy+dy*r)}" rx="{n(rx*r)}" ry="{n(ry*r)}" fill="{col2}"/>')
    return "\n".join(o)


def cloud(x, y, s):
    o = [f'<g fill="#f9fcf4" fill-opacity=".8" transform="translate({x} {y}) scale({s})">']
    for dx, dy, rx, ry in [(0, 0, 96, 26), (-66, 8, 58, 18), (72, 6, 62, 20), (10, -14, 52, 20)]:
        o.append(f'<ellipse cx="{dx}" cy="{dy}" rx="{rx}" ry="{ry}"/>')
    o.append("</g>")
    return "\n".join(o)


# ---------------------------------------------------------------- hills
BACK = [
    (0, 620, 80, 500, 240, 470, 420, 560),
    (420, 560, 560, 632, 680, 640, 800, 560),
    (800, 560, 960, 452, 1140, 462, 1280, 570),
    (1280, 570, 1400, 660, 1540, 660, 1680, 570),
    (1680, 570, 1820, 470, 2000, 480, 2140, 570),
    (2140, 570, 2240, 632, 2330, 620, 2400, 580),
]
MID = [
    (0, 730, 120, 640, 300, 620, 460, 700),
    (460, 700, 620, 782, 760, 790, 900, 710),
    (900, 710, 1040, 630, 1220, 630, 1360, 720),
    (1360, 720, 1500, 810, 1660, 810, 1800, 720),
    (1800, 720, 1940, 630, 2100, 640, 2250, 720),
    (2250, 720, 2320, 755, 2370, 750, 2400, 740),
]
FRONT = [
    (0, 840, 100, 770, 280, 760, 420, 820),
    (420, 820, 560, 880, 720, 880, 860, 820),
    (860, 820, 1000, 760, 1180, 760, 1320, 830),
    (1320, 830, 1460, 900, 1620, 900, 1760, 825),
    (1760, 825, 1900, 755, 2080, 760, 2220, 825),
    (2220, 825, 2300, 862, 2360, 860, 2400, 850),
]

# version 1 tones (green trees)
TONE_BIG = ("#6f9f50", "#83b25f", "#99c575", "#57853e")
TONE_MID = ("#79a758", "#8db969", "#a2cc80", "#618b49")
TONE_LT = ("#8ab46b", "#9dc580", "#b1d496", "#759f5a")
TONE_FAR = ("#b0cc96", "#bdd6a6", "#cbe0b8", "#a2c086")

# version 2 tones: green trees with a purple lotus flush
TONE_BIG_P = ("#7a8b74", "#967fb4", "#bda2d8", "#54456e")
TONE_MID_P = ("#83947c", "#9e88bb", "#c3aade", "#5d4e77")
TONE_LT_P = ("#92a18a", "#ac96c6", "#ccb6e4", "#6c5d86")
TONE_FAR_P = ("#b3c0aa", "#b9aaca", "#cec0de", "#9f94b2")

MID_TREES = [
    dict(cx=110, base=885, top=430, halfw=175, halfh=115, scale=0.60),
    dict(cx=2235, base=885, top=430, halfw=178, halfh=118, scale=0.60),
    dict(cx=1560, base=880, top=470, halfw=158, halfh=104, scale=0.55),
    dict(cx=768, base=872, top=548, halfw=118, halfh=76, scale=0.45),
    dict(cx=1740, base=880, top=560, halfw=105, halfh=68, scale=0.42),
    dict(cx=1050, base=885, top=470, halfw=165, halfh=108, scale=0.58),
    dict(cx=1305, base=892, top=400, halfw=212, halfh=138, scale=0.62),
    dict(cx=1950, base=902, top=330, halfw=235, halfh=158, scale=0.66),
]


def build_v1():
    rng = random.Random(SEED)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2400 1000" preserveAspectRatio="xMidYMid slice">']
    parts.append(DEFS)
    parts.append('<rect width="2400" height="1000" fill="url(#sky)"/>')
    parts.append('<circle cx="2030" cy="120" r="330" fill="url(#sun)"/>')
    parts.append(cloud(640, 100, 1.0))
    parts.append(cloud(1420, 78, 0.8))
    parts.append(cloud(310, 150, 0.7))

    # 1. back hill + grove
    parts.append(hill_svg(BACK, "#dcebc4"))
    for i in range(11):
        x = max(20, min(2380, 70 + i * 226 + rng.uniform(-50, 50)))
        by = hill_y(BACK, x) + rng.uniform(0, 18)
        h = rng.uniform(72, 122)
        r = h * rng.uniform(0.30, 0.40)
        parts.append(far_tree(x, by, h, r, rng))

    # 2. middle hill
    parts.append(hill_svg(MID, "#c3dca2"))

    # 3. far pale trees with small lotus vines, tucked behind the front hill
    for x in [90, 430, 760, 1180, 1420, 1680, 2135, 2360]:
        fy = hill_y(FRONT, x)
        top = fy - rng.uniform(170, 220)
        halfw = rng.uniform(62, 86)
        halfh = halfw * rng.uniform(0.62, 0.72)
        parts.append(tree(x, fy + 46, top, halfw, halfh, TONE_FAR, "url(#trunkFar)", rng,
                          scale=0.42, nvines=2, speckles=6))

    # 4. front hill
    parts.append(hill_svg(FRONT, "#aacd82"))

    # 5. main trees behind the big tree
    for base_spec in MID_TREES:
        spec = dict(base_spec)
        spec.update(tones=TONE_MID if spec["halfw"] > 170 else TONE_LT,
                    grad="url(#trunkMid)", nvines=3 if spec["scale"] >= 0.55 else 2)
        if spec["cx"] == 1305 or spec["cx"] == 1950:
            spec["nvines"] = 4
        parts.append(tree(rng=rng, **spec))

    # 6. the big lotus tree
    BX, BBASE, BTOP, BHW, BHH = 552, 905, 150, 368, 240
    BCY = BTOP + BHH
    big_back_vines = [
        (300, 450, 345, -95, 20, [(0.42, "bell", 10, 0.78), (0.68, "half", -16, 0.84), (0.96, "open", 8, 0.90)], 1),
        (400, 470, 330, -40, -16, [(0.40, "bud", -8, 0.72), (0.64, "half", 14, 0.86), (0.90, "bell", -6, 0.84)], -1),
        (492, 480, 280, -26, 14, [(0.42, "open", -12, 0.78), (0.74, "bud", 10, 0.74), (0.98, "bell", 8, 0.80)], 1),
        (590, 480, 370, 14, -20, [(0.34, "bud", -10, 0.76), (0.58, "half", 12, 0.86), (0.80, "bell", -14, 0.84), (0.99, "open", 4, 1.04)], -1),
        (680, 475, 320, 30, 16, [(0.40, "half", 18, 0.86), (0.68, "open", -10, 0.84), (0.94, "bud", 6, 0.76)], 1),
        (780, 455, 350, 62, -18, [(0.40, "bell", -10, 0.80), (0.66, "half", 16, 0.84), (0.94, "open", 14, 0.88)], -1),
        (860, 420, 340, 88, 16, [(0.46, "bud", 10, 0.72), (0.72, "bell", -8, 0.82), (0.97, "open", -10, 0.86)], 1),
    ]
    big_front_vines = [
        (470, 330, 300, -34, -14, [(0.55, "half", 12, 0.78), (0.86, "open", -8, 0.80)], 1),
        (640, 340, 290, 24, 14, [(0.50, "bud", -10, 0.72), (0.82, "bell", 8, 0.80)], -1),
    ]
    o = []
    xt = BX + 4
    yt = BCY + 0.34 * BHH
    o.append(trunk_svg(BX, BBASE, xt, yt, BHW * 0.16, BHW * 0.072, "url(#trunkBig)", rng, bark=6))
    o.append(branch(xt - 6, BCY + 0.62 * BHH, BX - 205, BCY + 0.30 * BHH, -40, 26))
    o.append(branch(xt + 6, BCY + 0.58 * BHH, BX + 215, BCY + 0.26 * BHH, 40, 24))
    o.append(branch(xt, BCY + 0.50 * BHH, BX + 60, BCY - 0.10 * BHH, 20, 20))
    for x0, y0, L, drift, curve, fl, side in big_back_vines:
        ts = [f[0] for f in fl]
        o.append(vine(x0, y0, L, drift, curve, fl, free_leaves(ts, rng, side=side), scale=1.0))
    o.append(crown(BX, BCY, BHW, BHH, TONE_BIG, rng, speckles=26))
    for x0, y0, L, drift, curve, fl, side in big_front_vines:
        ts = [f[0] for f in fl]
        o.append(vine(x0, y0, L, drift, curve, fl, free_leaves(ts, rng, side=side), scale=0.98))
    parts.append("\n".join(o))

    # 7. foreground grass and small lotus plants
    for i in range(38):
        x = rng.uniform(15, 2385)
        y = min(hill_y(FRONT, x) + rng.uniform(16, 150), 992)
        s = rng.uniform(0.7, 1.35)
        parts.append(f'<use href="#grass" transform="translate({n(x)} {n(y)}) scale({n(s)})" opacity=".9"/>')

    for x in [180, 330, 760, 940, 1150, 1400, 1620, 1840, 2100, 2300]:
        fy = hill_y(FRONT, x)
        y = min(fy + rng.uniform(55, 140), 990)
        shape = rng.choice(["half", "open", "bud", "half"])
        parts.append(ground_plant(x, y, shape, rng.uniform(0.34, 0.46), rng))

    parts.append("</svg>")
    return "\n".join(parts)


def build_v2():
    rng = random.Random(SEED)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2400 1000" preserveAspectRatio="xMidYMid slice">']
    parts.append(DEFS.replace("</defs>", DEFS_V2 + "\n</defs>"))
    parts.append('<rect width="2400" height="1000" fill="url(#sky)"/>')
    parts.append('<circle cx="2030" cy="120" r="330" fill="url(#sun)"/>')
    parts.append(cloud(640, 100, 1.0))
    parts.append(cloud(1420, 78, 0.8))
    parts.append(cloud(310, 150, 0.7))

    # 1. back hill + grove (hills darker than version 1)
    parts.append(hill_svg(BACK, "#c2d9a8"))
    for i in range(11):
        x = max(20, min(2380, 70 + i * 226 + rng.uniform(-50, 50)))
        by = hill_y(BACK, x) + rng.uniform(0, 18)
        h = rng.uniform(72, 122)
        r = h * rng.uniform(0.30, 0.40)
        parts.append(far_tree(x, by, h, r, rng, col="#cad4bd", col2="#bfc4c6", trunk="#ab988a"))

    # 2. middle hill
    parts.append(hill_svg(MID, "#a3c683"))

    # 3. far pale purple lotus trees
    for x in [90, 430, 760, 1180, 1420, 1680, 2135, 2360]:
        fy = hill_y(FRONT, x)
        top = fy - rng.uniform(170, 220)
        halfw = rng.uniform(62, 86)
        halfh = halfw * rng.uniform(0.62, 0.72)
        parts.append(tree_v2(x, fy + 46, top, halfw, halfh, TONE_FAR_P, "url(#trunkFarB)", rng,
                             scale=0.42, turns=2.2, wrap_flowers=2, speckles=6))

    # 4. front hill
    parts.append(hill_svg(FRONT, "#84b05d"))

    # 5. main trees behind the big tree
    for base_spec in MID_TREES:
        spec = dict(base_spec)
        spec.update(tones=TONE_MID_P if spec["halfw"] > 170 else TONE_LT_P,
                    grad="url(#trunkMidB)",
                    turns=2.4 + 1.4 * spec["scale"],
                    wrap_flowers=2 if spec["scale"] < 0.5 else (4 if spec["halfw"] > 200 else 3))
        parts.append(tree_v2(rng=rng, **spec))

    # 6. the big lotus tree
    BX, BBASE, BTOP, BHW, BHH = 552, 905, 150, 368, 240
    BCY = BTOP + BHH
    xt = BX + 4
    yt = BCY + 0.34 * BHH
    wb = BHW * 0.16
    wt = BHW * 0.072
    o = []
    wrap_back, wrap_front = trunk_wrap(BX, BBASE, xt, yt, wb, wt, rng, turns=4.4, scale=1.0,
                                       nflowers=5, pool=POOL_P)
    o.append(wrap_back)
    o.append(trunk_svg(BX, BBASE, xt, yt, wb, wt, "url(#trunkBigB)", rng, bark=6,
                       stroke="#3a2212", bark_col="#3a2110", bloom="url(#trunkBloom)"))
    o.append(wrap_front)
    o.append(base_grass_clump(BX, BBASE, wb, rng, scale=1.15))
    o.append(branch(xt - 6, BCY + 0.62 * BHH, BX - 205, BCY + 0.30 * BHH, -40, 26, col="#6a4628"))
    o.append(branch(xt + 6, BCY + 0.58 * BHH, BX + 215, BCY + 0.26 * BHH, 40, 24, col="#6a4628"))
    o.append(branch(xt, BCY + 0.50 * BHH, BX + 60, BCY - 0.10 * BHH, 20, 20, col="#6a4628"))
    o.append(crown_blooms(BX, BCY, BHW, BHH, rng, 9, 1.05, ("bud", "half", "open"), where="back"))
    o.append(crown(BX, BCY, BHW, BHH, TONE_BIG_P, rng, speckles=26, spec=SPECK_V2))
    o.append(crown_blooms(BX, BCY, BHW, BHH, rng, 19, 1.05, POOL_P, where="front"))
    parts.append("\n".join(o))

    # 7. foreground grass and small lotus plants
    for i in range(72):
        x = rng.uniform(15, 2385)
        y = min(hill_y(FRONT, x) + rng.uniform(14, 150), 994)
        s = rng.uniform(0.65, 1.2)
        parts.append(f'<use href="#grass2" transform="translate({n(x)} {n(y)}) scale({n(s)})" opacity="{1 if i % 3 else 0.9}"/>')

    for x in [180, 330, 760, 940, 1150, 1400, 1620, 1840, 2100, 2300]:
        fy = hill_y(FRONT, x)
        y = min(fy + rng.uniform(55, 140), 990)
        shape = rng.choice(["half", "open", "bud", "half"])
        parts.append(ground_plant(x, y, shape, rng.uniform(0.34, 0.46), rng))

    parts.append("</svg>")
    return "\n".join(parts)


def ground_plant(x, y, shape, s, rng):
    h = 36 * s / 0.4
    dx = rng.uniform(-10, 10)
    top = (x + dx, y - h)
    mid = (x - dx * 0.6, y - h * 0.5)
    o = [f'<path d="M{n(x)} {n(y)} Q{n(mid[0])} {n(mid[1])} {n(top[0])} {n(top[1])}" fill="none" stroke="#4a7a28" stroke-width="{n(3.2*s)}" stroke-linecap="round"/>']
    o.append(f'<use href="#leaf" transform="translate({n(x)} {n(y-h*0.32)}) rotate({n(-30+rng.uniform(-12,12))}) scale({n(s*0.9)})"/>')
    o.append(f'<use href="#leaf" transform="translate({n(x)} {n(y-h*0.32)}) rotate({n(210+rng.uniform(-12,12))}) scale({n(s*0.9)})"/>')
    o.append(f'<use href="#lotus-{shape}" transform="translate({n(top[0])} {n(top[1])}) rotate({n(rng.uniform(-14,14))}) scale({n(s)})"/>')
    return "\n".join(o)


def build(variant):
    if variant == "v2":
        return build_v2()
    return build_v1()


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "v1"
    jobs = []
    if arg in ("v1", "all"):
        jobs.append(("v1", GARDEN_V1))
    if arg in ("v2", "all"):
        jobs.append(("v2", GARDEN_V2))
    if not jobs:
        raise SystemExit("usage: garden_gen.py [v1|v2|all]")
    for variant, out in jobs:
        svg = build(variant)
        with open(out, "w") as fh:
            fh.write(svg + "\n")
        print("wrote", out, len(svg), "bytes")
