#!/usr/bin/env python3
"""Order journey demo: one order (#1049) moving through every status, 18 s loop."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from make_directions import Iso, IND  # noqa: E402
import make_voxel_live as V  # noqa: E402

ROOT = sys.argv[1]
PROJ = os.path.join(ROOT, "project")
os.makedirs(PROJ, exist_ok=True)

I = V.ISO
P = I.P
INK, MUTED, LINE = "#2E2A33", "#7F7770", "#E4DFD9"
STEP = 3          # seconds per step
N = 6
CYCLE = STEP * N  # 18 s

STEPS = [
    ("new", "New order", "Customer orders at the counter.", "Customer walks in; New +1"),
    ("confirmed", "Paid and confirmed", "KHQR paid; the cashier pins the ticket on the rail.", "Cashier walks to the rail; Confirmed +1"),
    ("baking", "Baking", "The chef collects the ticket and loads the oven.", "Chef walks rail to oven; Baking +1"),
    ("decorating", "Decorating", "The decorator fetches the cake from the oven.", "Decorator carries cake; Decorating +1"),
    ("ready", "Ready for pickup", "The packer boxes it and walks it to the shelf.", "Packer carries box; Ready +1"),
    ("done", "Picked up", "Customer collects the box and leaves.", "Customer walks out; Done +1"),
]
# where the order marker sits for each step (X, Y, Z)
SPOTS = [(22, 21.2, 6.4), (0.2, 6.5, 7.6), (12, 6.4, 7.6), (25.5, 6.0, 7.2), (38, 19.6, 7.4), (27, 41, 3.6)]
pts = [P(*s) for s in SPOTS]
base = pts[0]

pct = lambda sec: f"{sec / CYCLE * 100:.2f}%"

# order marker travels with the staff member handling it (t seconds, spot index)
HERO = [(0, 0), (3.4, 0), (4.6, 1), (7.4, 1), (8.4, 2), (10.3, 2), (11.2, 3), (13.0, 3), (14.4, 4), (15.4, 4), (16.6, 5), (17.99, 5)]
kf = []
for t, i in HERO:
    x, y = pts[i]
    kf.append(f"{t / CYCLE * 100:.2f}%{{transform:translate({x - base[0]}px,{y - base[1]}px)}}")
hero_kf = "@keyframes hero{" + "".join(kf) + "}"

# staff routes, timed to each status change
R_MVPACK = [(0, 34.2, 8), (12.0, 34.2, 8), (12.6, 29.2, 8.4), (13.0, 29.2, 8.4), (13.5, 31, 12), (14.0, 31, 21.8), (14.4, 36.5, 22.2), (14.8, 36.5, 22.2), (15.2, 31, 21.8), (15.7, 31, 12), (16.2, 34.2, 8), (18, 34.2, 8)]
R_MVDECO = [(0, 25.5, 8), (9.0, 25.5, 8), (9.9, 16.2, 8.6), (10.3, 16.2, 8.6), (11.2, 25.5, 8), (18, 25.5, 8)]
R_MVCHEF = [(0, 12, 8), (6.0, 12, 8), (7.0, 3.6, 10.4), (7.4, 3.6, 10.4), (8.4, 12, 8), (18, 12, 8)]
R_MVCASH = [(0, 21, 15.2), (3.2, 21, 15.2), (3.9, 12, 12.5), (4.6, 3.0, 10.2), (5.0, 3.0, 10.2), (5.6, 12, 12.5), (6.2, 21, 15.2), (18, 21, 15.2)]
STAFF = (
    V.path_kf("mvcash", R_MVCASH, CYCLE)
    + V.win_kf("ccash", [(3.2, 4.6)], CYCLE)
    + V.path_kf("mvchef", R_MVCHEF, CYCLE)
    + V.win_kf("cchef", [(7.4, 8.4)], CYCLE)
    + V.path_kf("mvdeco", R_MVDECO, CYCLE)
    + V.win_kf("cdeco", [(10.3, 11.2)], CYCLE)
    + V.path_kf("mvpack", R_MVPACK, CYCLE)
    + V.win_kf("cpack", [(13.0, 14.4)], CYCLE)
    + V.win_kf("tk4", [(4.6, 7.3)], CYCLE)
    + V.win_kf("shelfbox", [(14.4, 16.2)], CYCLE)
    + V.win_kf("pack2", [(13.8, 15.4)], CYCLE)
    + "@keyframes pack1{0%,76.6%{opacity:1}76.7%,85.5%{opacity:0}85.6%,100%{opacity:1}}"
    + f".mv-cash{{animation:mvcash {CYCLE}s linear infinite}}.carry-cash{{animation:ccash {CYCLE}s linear infinite}}"
    + f".mv-chef{{animation:mvchef {CYCLE}s linear infinite}}.carry-chef{{animation:cchef {CYCLE}s linear infinite}}"
    + f".mv-deco{{animation:mvdeco {CYCLE}s linear infinite}}.carry-deco{{animation:cdeco {CYCLE}s linear infinite}}"
    + f".mv-pack{{animation:mvpack {CYCLE}s linear infinite,pack1 {CYCLE}s linear infinite}}.mv-pack2{{animation:mvpack {CYCLE}s linear infinite,pack2 {CYCLE}s linear infinite}}"
    + f".carry-pack,.carry-pack2{{animation:cpack {CYCLE}s linear infinite}}.tk4{{animation:tk4 {CYCLE}s linear infinite}}.shelfbox{{animation:shelfbox {CYCLE}s linear infinite}}"
)

# customer: walk in (0-2s), to bench (3.6-5s), wait, to shelf (15-16.2s), out (16.2-18s)
cb = P(22, 22.8)
def d(X, Y):
    q = P(X, Y)
    return f"{q[0]-cb[0]}px,{q[1]-cb[1]}px"
cust_kf = ("@keyframes cust{0%{transform:translate(" + d(26, 44) + ");opacity:0}3%{opacity:1}11%,19%{transform:translate(0,0)}"
           "28%,82%{transform:translate(" + d(6.8, 35.5) + ")}90%{transform:translate(" + d(35.5, 23.6) + ");opacity:1}"
           "98%{transform:translate(" + d(27, 44.5) + ");opacity:0}100%{opacity:0}}")
CUST_WIN = [(0, 0.11 * CYCLE), (0.19 * CYCLE, 0.28 * CYCLE), (0.82 * CYCLE, 0.98 * CYCLE)]
box_kf = "@keyframes cbox{0%,88%{opacity:0}90%,98%{opacity:1}100%{opacity:0}}"
win = 100 / N
_k = []
for i in range(N):
    a, b = i * win, (i + 1) * win
    a0, b0 = max(a - 0.01, 0), min(b + 0.01, 100)
    pre = f"0%,{a0:.2f}%" if i else ""
    on = (f"{pre}{{opacity:0}}" if i else "") + f"{a:.2f}%,{b:.2f}%{{opacity:1}}" + (f"{b0:.2f}%,100%{{opacity:0}}" if i < N - 1 else "")
    off = (f"{pre}{{opacity:1}}" if i else "") + f"{a:.2f}%,{b:.2f}%{{opacity:0}}" + (f"{b0:.2f}%,100%{{opacity:1}}" if i < N - 1 else "")
    cd = (f"{pre}{{background:#FFFFFF;border-color:#E4DFD9}}" if i else "") + f"{a:.2f}%,{b:.2f}%{{background:#E9EEFB;border-color:#6683E0}}" + (f"{b0:.2f}%,100%{{background:#FFFFFF;border-color:#E4DFD9}}" if i < N - 1 else "")
    rg = (f"{pre}{{opacity:0;transform:scale(.6)}}" if i else "") + f"{a+0.5:.2f}%{{opacity:1;transform:scale(.8)}}{b-0.3:.2f}%{{opacity:.9;transform:scale(1.15)}}" + (f"{b0:.2f}%,100%{{opacity:0}}" if i < N - 1 else "")
    _k.append(f"@keyframes on{i}{{{on}}}@keyframes off{i}{{{off}}}@keyframes cd{i}{{{cd}}}@keyframes rg{i}{{{rg}}}"
              f".on{i}{{animation:on{i} {CYCLE}s linear infinite}}.off{i}{{animation:off{i} {CYCLE}s linear infinite}}.cd{i}{{animation:cd{i} {CYCLE}s linear infinite}}"
              f".rg{i}{{transform-box:fill-box;transform-origin:center;animation:rg{i} {CYCLE}s linear infinite}}")
CSS = (V.CSS + "\n" + STAFF + "\n" + hero_kf + "\n" + cust_kf + box_kf + "\n" + "".join(_k) + "\n"
       "@keyframes bar{0%{transform:scaleX(0)}100%{transform:scaleX(1)}}"
       f".hero{{animation:hero {CYCLE}s cubic-bezier(.4,0,.2,1) infinite}}.cust{{animation:cust {CYCLE}s linear infinite}}.cbox{{animation:cbox {CYCLE}s linear infinite}}"
       f".bar{{transform-origin:0 50%;animation:bar {CYCLE}s linear infinite}}"
       + V.step_css("mv-cash", V.walk_windows(R_MVCASH), CYCLE) + V.step_css("mv-chef", V.walk_windows(R_MVCHEF), CYCLE)
       + V.step_css("mv-deco", V.walk_windows(R_MVDECO), CYCLE) + V.step_css("mv-pack", V.walk_windows(R_MVPACK), CYCLE)
       + V.step_css("mv-pack2", V.walk_windows(R_MVPACK), CYCLE) + V.step_css("cust", CUST_WIN, CYCLE))


def delay(i):
    return f"animation-delay:{i * STEP}s"


def scene():
    s = V.scene(journey=True)
    s = s[: s.rindex("</svg>")]
    o = [s]
    # station rings that light up when the order arrives
    for i, (X, Y, Z) in enumerate(SPOTS):
        x, y = P(X, Y, 0)
        if i == 1:
            x, y = P(2.0, 6.5, 0)
        o.append(f'<ellipse class="rg{i}" cx="{x}" cy="{y}" rx="46" ry="20" fill="none" stroke="{IND[STEPS[i][0]][0]}" stroke-width="3"/>')
    # paid toast during step 2
    t = P(21, 15.2, 7.0)
    o.append(f'<g class="on1" opacity="0"><rect x="{t[0]-72}" y="{t[1]-40}" width="144" height="34" rx="17" fill="#3450B0"/>'
             f'<path d="M{t[0]-56} {t[1]-23} l5 5 l9 -10" fill="none" stroke="#FFFFFF" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<text x="{t[0]+10}" y="{t[1]-18}" font-size="14" font-weight="700" fill="#FFFFFF" text-anchor="middle">Paid by KHQR</text></g>')
    # the customer for this order
    cust = V_vox(22, 22.8)
    o.append(f'<g class="cust">{cust}</g>')
    # order marker: pill with number + current status, stem down
    bx, by = base
    o.append(f'<g class="hero"><line x1="{bx}" y1="{by-8}" x2="{bx}" y2="{by+26}" stroke="#24398A" stroke-width="2"/><circle cx="{bx}" cy="{by+26}" r="4" fill="#24398A"/>'
             f'<rect x="{bx-100}" y="{by-52}" width="200" height="46" rx="23" fill="#24398A"/>'
             f'<text x="{bx-80}" y="{by-23}" font-size="16" font-weight="700" fill="#FFFFFF">#1049</text>')
    for i, (k, name, _, _) in enumerate(STEPS):
        o.append(f'<text class="on{i}"{' opacity="0"' if i else ''} x="{bx+80}" y="{by-23}" font-size="14" font-weight="600" fill="#C9D4F5" text-anchor="end">{["New", "Paid", "Baking", "Decorating", "Ready", "Picked up"][i]}</text>')
    o.append('</g>')
    e = P(22, 36)
    o.append(f'<text x="{e[0]}" y="{e[1]+30}" font-size="13" fill="{MUTED}" text-anchor="middle">Entrance</text>')
    o.append('</svg>')
    return "".join(o)


def V_vox(cx, cy):
    """Customer figure built with the same voxel helpers, carrying a box that appears at pickup."""
    s = []
    x, y = P(cx, cy)
    s.append(f'<ellipse cx="{x}" cy="{y}" rx="22" ry="9" fill="#3A3530" opacity="0.08"/>')
    s.append('<g class="bob2">')
    s.append(f'<g class="lgA">{I.box(cx - 0.8, cy - 0.35, 0, 0.75, 0.7, 1.0, "#55525A")}</g><g class="lgB">{I.box(cx + 0.05, cy - 0.35, 0, 0.75, 0.7, 1.0, "#55525A")}</g>')
    s.append(I.box(cx - 0.9, cy - 0.6, 1.0, 1.8, 1.2, 1.5, "#A9BCF3"))
    s.append(I.box(cx - 1.05, cy - 1.0, 2.5, 2.1, 2.0, 1.9, "#C9976F"))
    s.append(I.faceY(cx - 0.6, cx - 0.35, cy + 1.0, 3.25, 3.6, INK)); s.append(I.faceY(cx + 0.35, cx + 0.6, cy + 1.0, 3.25, 3.6, INK))
    s.append(I.box(cx - 1.1, cy - 1.05, 4.2, 2.2, 2.1, 0.55, "#2F2724"))
    s.append(f'<g class="cbox">{I.box(cx - 0.9, cy + 0.6, 1.4, 1.8, 1.0, 1.2, "#FFFFFF")}{I.faceY(cx - 0.1, cx + 0.1, cy + 1.6, 1.4, 2.6, "#6683E0")}</g>')
    s.append('</g>')
    return "".join(s)


def chips():
    base_counts = {"new": 0, "confirmed": 4, "baking": 3, "decorating": 2, "ready": 5, "done": 18}
    out = []
    for i, (k, name, _, _) in enumerate(STEPS):
        col, fg = IND[k]
        n = base_counts[k]
        label = {"new": "New", "confirmed": "Confirmed", "baking": "Baking", "decorating": "Decorating", "ready": "Ready", "done": "Done today"}[k]
        out.append(f'<div style="display: flex; align-items: center; gap: 8px; padding: 5px 14px 5px 5px; border-radius: 999px; background: #FFFFFF; border: 1px solid {LINE}">'
                   f'<span style="position: relative; display: inline-flex; align-items: center; justify-content: center; min-width: 28px; height: 28px; border-radius: 14px; background: {col}; color: {fg}; font-size: 14px; font-weight: 700">'
                   f'<span class="off{i}">{n}</span><span class="on{i}" style="position: absolute; opacity: 0">{n+1}</span></span>'
                   f'<span style="font-size: 14px; font-weight: 600; color: {INK}">{label}</span></div>')
    return "".join(out)


def steps_panel():
    cards = []
    for i, (k, name, desc, anim) in enumerate(STEPS):
        col, fg = IND[k]
        cards.append(f'<div class="cd{i}" style="display: flex; gap: 14px; align-items: flex-start; padding: 14px 16px; border-radius: 12px; background: #FFFFFF; border: 1px solid {LINE}">'
                     f'<span style="flex: none; display: inline-flex; align-items: center; justify-content: center; width: 30px; height: 30px; border-radius: 15px; background: {col}; color: {fg}; font-size: 14px; font-weight: 700">{i+1}</span>'
                     f'<div style="display: flex; flex-direction: column; gap: 3px"><span style="font-size: 16px; font-weight: 700; color: {INK}">{name}</span>'
                     f'<span style="font-size: 14px; color: {INK}">{desc}</span><span style="font-size: 13px; color: {MUTED}">{anim}</span></div></div>')
    return (f'<aside style="width: 400px; flex: none; box-sizing: border-box; padding: 24px 22px; border-radius: 18px; background: #FFFFFF; border: 1px solid {LINE}; display: flex; flex-direction: column; gap: 10px">'
            f'<div style="display: flex; flex-direction: column; gap: 4px"><h2 style="margin: 0; font-size: 22px; font-weight: 600; color: {INK}">Order #1049, 2-tier birthday cake</h2>'
            f'<span style="font-size: 14px; color: {MUTED}">One order through every status, 3 seconds per step</span></div>'
            f'<div style="height: 6px; border-radius: 3px; background: #EEEAE5; overflow: hidden"><div class="bar" style="height: 6px; background: #6683E0"></div></div>'
            + "".join(cards) +
            f'<div style="margin-top: 4px; padding: 12px 14px; border-radius: 12px; background: #FAF8F5; border: 1px solid {LINE}; display: flex; flex-direction: column; gap: 4px">'
            f'<span style="font-size: 14px; font-weight: 700; color: {INK}">Other paths</span>'
            f'<span style="font-size: 13px; color: {INK}">Delivery: at step 6 the rider by the entrance collects the box from the shelf and leaves through the entrance.</span>'
            f'<span style="font-size: 13px; color: {INK}">Cancelled: the marker fades out with a grey label.</span>'
            f'<span style="font-size: 13px; color: {INK}">Skipped step: the marker moves straight to the new station.</span></div></aside>')


def page():
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Order journey demo</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap">
<style>
body{{margin:0}}
{CSS.replace(chr(10), "")}
</style>
</helmet>
<div style="width: 1600px; height: 1000px; box-sizing: border-box; padding: 28px; background: #F4F1ED; font-family: DM Sans, sans-serif; color: {INK}; display: flex; flex-direction: column; gap: 22px">
<header style="display: flex; align-items: center; justify-content: space-between; gap: 24px">
<div style="display: flex; align-items: baseline; gap: 16px">
<h1 style="margin: 0; font-size: 34px; font-weight: 600; letter-spacing: -0.01em; color: {INK}">Order journey</h1>
<span style="font-size: 14px; color: {MUTED}">How a status change animates</span>
</div>
<div style="display: flex; gap: 8px; flex-wrap: wrap; justify-content: flex-end">{chips()}</div>
</header>
<div style="flex: 1; display: flex; gap: 22px; min-height: 0">
{V.zoom_wrap(scene(), LINE)}
{steps_panel()}
</div>
</div>
</x-dc>
{V.ZOOM_SCRIPT}
</body>
</html>
'''


html = page()
with open(os.path.join(PROJ, "Journey.dc.html"), "w", encoding="utf-8") as f:
    f.write(html)
print("Journey.dc.html", len(html), "helmet css lines", CSS.count("\n") + 1)
