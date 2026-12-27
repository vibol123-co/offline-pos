#!/usr/bin/env python3
"""Build three Design-canvas artboards: A Porcelain, B Architect's plan, C Refined voxel."""
import json
import math
import os
import sys


C30 = math.cos(math.radians(30))
IND = {  # one indigo family; darker = further along
    "new": ("#A9BCF3", "#1E2B5E"), "confirmed": ("#8AA3EC", "#1E2B5E"), "baking": ("#6683E0", "#FFFFFF"),
    "decorating": ("#4B67CC", "#FFFFFF"), "ready": ("#3450B0", "#FFFFFF"), "delivery": ("#24398A", "#FFFFFF"),
    "done": ("#8B8F99", "#FFFFFF"),
}
NAMES = {"new": "New", "confirmed": "Confirmed", "baking": "Baking", "decorating": "Decorating",
         "ready": "Ready", "delivery": "Delivery", "done": "Done today"}
COUNTS = {"new": 1, "confirmed": 4, "baking": 3, "decorating": 2, "ready": 5, "delivery": 1, "done": 18}
SWAP = {"baking": 2, "ready": 6, "done": 19}
ROWS = [
    ("new", "#1048", "2-tier birthday cake", "just now"),
    ("confirmed", "#1047", "Pandan coconut mousse", "due 16:00"),
    ("baking", "#1044", "Kampot pepper caramel", "18 min in oven"),
    ("decorating", "#1042", "Rose wedding cake", "icing, 25 min"),
    ("ready", "#1038", "Mondulkiri honey tart", "waiting 6 min"),
    ("delivery", "#1036", "Office box, Sorya Tower", "rider en route"),
]


def shade(hexc, f):
    h = hexc.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    if f >= 0:
        r, g, b = (int(c + (255 - c) * f) for c in (r, g, b))
    else:
        r, g, b = (int(c * (1 + f)) for c in (r, g, b))
    return f"#{r:02X}{g:02X}{b:02X}"


# ------------------------------------------------------------- isometric helpers
class Iso:
    def __init__(self, ox, oy, s):
        self.ox, self.oy, self.s = ox, oy, s

    def P(self, X, Y, Z=0.0):
        return (round(self.ox + (X - Y) * C30 * self.s), round(self.oy + (X + Y) * 0.5 * self.s - Z * self.s))

    def poly(self, pts, fill, extra=""):
        return f'<polygon points="{" ".join(f"{x},{y}" for x, y in pts)}" fill="{fill}"{extra}/>'

    def box(self, X, Y, Z, dx, dy, dz, col, top=None, side=-0.10, front=0.0):
        P = self.P
        t = top or shade(col, 0.35)
        return (self.poly([P(X, Y + dy, Z), P(X + dx, Y + dy, Z), P(X + dx, Y + dy, Z + dz), P(X, Y + dy, Z + dz)], shade(col, front)) +
                self.poly([P(X + dx, Y, Z), P(X + dx, Y + dy, Z), P(X + dx, Y + dy, Z + dz), P(X + dx, Y, Z + dz)], shade(col, side)) +
                self.poly([P(X, Y, Z + dz), P(X + dx, Y, Z + dz), P(X + dx, Y + dy, Z + dz), P(X, Y + dy, Z + dz)], t))

    def faceY(self, X1, X2, Yp, Z1, Z2, col):
        P = self.P
        return self.poly([P(X1, Yp, Z1), P(X2, Yp, Z1), P(X2, Yp, Z2), P(X1, Yp, Z2)], col)

    def faceX(self, Xp, Y1, Y2, Z1, Z2, col):
        P = self.P
        return self.poly([P(Xp, Y1, Z1), P(Xp, Y2, Z1), P(Xp, Y2, Z2), P(Xp, Y1, Z2)], col)

    def shadow(self, X, Y, dx, dy, off=1.2, op=0.07):
        P = self.P
        return self.poly([P(X + off, Y + off), P(X + dx + off, Y + off), P(X + dx + off, Y + dy + off), P(X + off, Y + dy + off)], "#3A3530", f' opacity="{op}"')


# ------------------------------------------------------------- shared page chrome
def chips(font, card_bg, line, ink):
    out = []
    for k in ["new", "confirmed", "baking", "decorating", "ready", "delivery", "done"]:
        col, fg = IND[k]
        if k in SWAP:
            num = (f'<span style="position: relative; display: inline-block; width: 22px; text-align: center">'
                   f'<span class="numA">{COUNTS[k]}</span><span class="numB" style="position: absolute; left: 0; right: 0; opacity: 0">{SWAP[k]}</span></span>')
        else:
            num = str(COUNTS[k])
        out.append(f'<div style="display: flex; align-items: center; gap: 8px; padding: 5px 14px 5px 5px; border-radius: 999px; background: {card_bg}; border: 1px solid {line}">'
                   f'<span style="display: inline-flex; align-items: center; justify-content: center; min-width: 28px; height: 28px; border-radius: 14px; background: {col}; color: {fg}; font-size: 14px; font-weight: 700">{num}</span>'
                   f'<span style="font-size: 14px; font-weight: 600; color: {ink}">{NAMES[k]}</span></div>')
    return "".join(out)


def panel(card_bg, row_bg, line, ink, muted, radius, title_font):
    rows = []
    for k, num, item, meta in ROWS:
        col, fg = IND[k]
        rows.append(f'<div style="display: flex; gap: 14px; align-items: flex-start; padding: 14px 16px; border-radius: {max(radius-8,4)}px; background: {row_bg}; border: 1px solid {line}">'
                    f'<span style="width: 4px; align-self: stretch; border-radius: 2px; background: {col}"></span>'
                    f'<div style="flex: 1; display: flex; flex-direction: column; gap: 3px">'
                    f'<div style="display: flex; justify-content: space-between; align-items: center"><span style="font-size: 15px; font-weight: 700; color: {ink}">{num}</span>'
                    f'<span style="font-size: 12px; font-weight: 700; padding: 4px 10px; border-radius: 999px; background: {col}; color: {fg}">{NAMES[k] if k != "done" else "Done"}</span></div>'
                    f'<span style="font-size: 15px; color: {ink}">{item}</span><span style="font-size: 13px; color: {muted}">{meta}</span></div></div>')
    prog = "".join(f'<span style="flex: 1; height: 26px; border-radius: 6px; background: {IND[k][0]}; color: {IND[k][1]}; font-size: 12px; font-weight: 700; display: flex; align-items: center; justify-content: center">{i+1}</span>'
                   for i, k in enumerate(["new", "confirmed", "baking", "decorating", "ready", "delivery", "done"]))
    return (f'<aside style="width: 400px; flex: none; box-sizing: border-box; padding: 26px 22px; border-radius: {radius}px; background: {card_bg}; border: 1px solid {line}; display: flex; flex-direction: column; gap: 12px">'
            f'<div style="display: flex; justify-content: space-between; align-items: baseline"><h2 style="margin: 0; font-family: {title_font}; font-size: 24px; font-weight: 600; color: {ink}">Orders</h2><span style="font-size: 14px; color: {muted}">16 active</span></div>'
            + "".join(rows) +
            f'<div style="margin-top: 8px; display: flex; flex-direction: column; gap: 8px"><span style="font-size: 14px; font-weight: 700; color: {ink}">Order progress</span>'
            f'<div style="display: flex; gap: 4px">{prog}</div>'
            f'<span style="font-size: 12px; color: {muted}">1 New, 2 Confirmed, 3 Baking, 4 Decorating, 5 Ready, 6 Delivery, 7 Done</span></div></aside>')


ANIM = """@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}
@keyframes steam{0%{transform:translateY(0) scale(.6);opacity:0}25%{opacity:.7}100%{transform:translateY(-40px) scale(1.3);opacity:0}}
@keyframes swapA{0%,49%{opacity:1}50%,100%{opacity:0}}@keyframes swapB{0%,49%{opacity:0}50%,100%{opacity:1}}
@keyframes pop{0%,48%,58%,100%{transform:scale(1)}52%{transform:scale(1.12)}}
@keyframes march{to{stroke-dashoffset:-24}}@keyframes glow{0%,100%{opacity:.5}50%{opacity:1}}
@keyframes livedot{0%,100%{opacity:1}50%{opacity:.25}}
.bob{animation:bob 1.6s ease-in-out infinite}.bob2{animation:bob 1.1s ease-in-out infinite}
.steam>*{animation:steam 2.6s ease-out infinite;opacity:0}.steam>*:nth-child(2){animation-delay:.9s}.steam>*:nth-child(3){animation-delay:1.8s}
.numA{animation:swapA 12s steps(1) infinite}.numB{animation:swapB 12s steps(1) infinite}
.pop{transform-box:fill-box;transform-origin:50% 100%;animation:pop 12s ease-in-out infinite}
.march{animation:march 1.4s linear infinite}.glow{animation:glow 2s ease-in-out infinite}.livedot{animation:livedot 1.4s ease-in-out infinite}"""


def page(title, font_link, body_font, title_font, bg, card_bg, row_bg, line, ink, muted, radius, scene, extra_css, scene_bg):
    html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="{font_link}">
<style>
body{{margin:0}}
{ANIM}
{extra_css}
</style>
</helmet>
<div style="width: 1600px; height: 1000px; box-sizing: border-box; padding: 28px; background: {bg}; font-family: {body_font}; color: {ink}; display: flex; flex-direction: column; gap: 22px">
<header style="display: flex; align-items: center; justify-content: space-between; gap: 24px">
<div style="display: flex; align-items: baseline; gap: 16px">
<h1 style="margin: 0; font-family: {title_font}; font-size: 34px; font-weight: 600; letter-spacing: -0.01em; color: {ink}">Live kitchen</h1>
<span style="display: inline-flex; align-items: center; gap: 6px; font-size: 14px; font-weight: 600; color: #3450B0"><span class="livedot" style="width: 8px; height: 8px; border-radius: 4px; background: #3450B0"></span>Live</span>
<span style="font-size: 14px; color: {muted}">14:32</span>
</div>
<div style="display: flex; gap: 8px; flex-wrap: wrap; justify-content: flex-end">{chips(body_font, card_bg, line, ink)}</div>
</header>
<div style="flex: 1; display: flex; gap: 22px; min-height: 0">
<div style="flex: 1; border-radius: {radius}px; background: {scene_bg}; border: 1px solid {line}; overflow: hidden; position: relative">
{scene}
</div>
{panel(card_bg, row_bg, line, ink, muted, radius, title_font)}
</div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1600,"height":1000}}}}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>
'''
    return html


def badge_svg(x, y, key, label=None, swap=False, font="inherit", bg="#FFFFFF", line="#E4E0DA", ink="#26232B", cls=""):
    col, fg = IND[key]
    lab = label or NAMES[key]
    w = 52 + len(lab) * 9
    bx, by = x - w / 2, y - 50
    num = (f'<text class="numA" x="{bx+20:.0f}" y="{by+25:.0f}" font-size="16" font-weight="700" fill="{fg}" text-anchor="middle">{COUNTS[key]}</text>'
           f'<text class="numB" x="{bx+20:.0f}" y="{by+25:.0f}" font-size="16" font-weight="700" fill="{fg}" text-anchor="middle" opacity="0">{SWAP[key]}</text>') if swap else \
        f'<text x="{bx+20:.0f}" y="{by+25:.0f}" font-size="16" font-weight="700" fill="{fg}" text-anchor="middle">{COUNTS[key]}</text>'
    return (f'<g class="{"pop " if swap else ""}{cls}"><line x1="{x:.0f}" y1="{by+36:.0f}" x2="{x:.0f}" y2="{y:.0f}" stroke="{col}" stroke-width="1.5"/>'
            f'<rect x="{bx:.0f}" y="{by:.0f}" width="{w:.0f}" height="36" rx="18" fill="{bg}" stroke="{line}"/>'
            f'<circle cx="{bx+20:.0f}" cy="{by+18:.0f}" r="13" fill="{col}"/>{num}'
            f'<text x="{bx+40:.0f}" y="{by+24:.0f}" font-size="15" font-weight="600" fill="{ink}">{lab}</text></g>')


# =============================================================== A · PORCELAIN
def scene_a():
    I = Iso(500, 250, 15)
    P = I.P
    o = []
    o.append('<svg width="1122" height="866" viewBox="0 0 1122 866" role="img" aria-label="Porcelain-style isometric bakery: soft white rooms, rounded figures at each station" font-family="Manrope, sans-serif">')
    WALL, FLOOR, STONE = "#ECE8E3", "#F6F4F1", "#E3DED8"
    # floor + walls
    o.append(I.poly([P(0, 0), P(44, 0), P(44, 36), P(0, 36)], FLOOR))
    o.append(I.poly([P(0, 17), P(44, 17), P(44, 17.6), P(0, 17.6)], "#EEEAE5"))
    o.append(I.poly([P(0, 36), P(44, 36), P(44, 36, -0.6), P(0, 36, -0.6)], "#E2DDD6"))
    o.append(I.poly([P(44, 0), P(44, 36), P(44, 36, -0.6), P(44, 0, -0.6)], "#D7D1C9"))
    o.append(I.box(-0.6, 0, 0, 0.6, 36, 9, WALL, side=-0.02, front=-0.04))
    o.append(I.box(0, -0.6, 0, 44, 0.6, 9, WALL, side=-0.02, front=0.02))
    # arched window on back wall
    for X in (17, 20.2, 23.4):
        o.append(I.faceY(X, X + 2.6, 0, 3.2, 7.6, "#E3E9F7"))
    # pendant lamps above counter
    for X in (17, 22, 27):
        t, b = P(X, 18.2, 10), P(X, 18.2, 7.8)
        o.append(f'<line x1="{t[0]}" y1="{t[1]}" x2="{b[0]}" y2="{b[1]}" stroke="#BDB6AD" stroke-width="1.2"/>')
        o.append(f'<path d="M{b[0]-14} {b[1]+10} Q{b[0]} {b[1]-8} {b[0]+14} {b[1]+10} Z" fill="#FFFFFF" stroke="#E2DCD4"/>')
    # route on floor
    def route(pts):
        d = "M" + " L".join(f"{P(x, y)[0]} {P(x, y)[1]}" for x, y in pts)
        return f'<path class="march" d="{d}" fill="none" stroke="#B9C7F2" stroke-width="2.5" stroke-dasharray="2 10" stroke-linecap="round"/>'
    o.append(route([(22, 35), (22, 22.5)]))
    o.append(route([(19, 16), (8, 10), (15, 10.5), (34, 10.5), (37, 18)]))
    # kitchen pieces: rounded-feel slabs
    o.append(I.shadow(9, 1, 6, 3.4)); o.append(I.box(9, 1, 0, 6, 3.4, 6, "#E9E6E2"))
    o.append(I.faceY(9.8, 14.2, 4.4, 1.4, 4.6, "#D8D3CC"))
    o.append(f'<g class="glow">{I.faceY(10.3, 13.7, 4.4, 1.9, 4.1, "#F5D9B8")}</g>')
    st = P(12, 2.7, 6.3)
    o.append(f'<g class="steam" fill="#FFFFFF"><circle cx="{st[0]-9}" cy="{st[1]}" r="7"/><circle cx="{st[0]+3}" cy="{st[1]-3}" r="8"/><circle cx="{st[0]+14}" cy="{st[1]}" r="6"/></g>')
    o.append(I.shadow(22, 1.5, 7, 3.4)); o.append(I.box(22, 1.5, 0, 7, 3.4, 2.6, "#E7E2DC"))
    c = P(25.5, 3.2, 2.6)
    o.append(f'<ellipse cx="{c[0]}" cy="{c[1]-14}" rx="26" ry="11" fill="#FFFFFF"/><rect x="{c[0]-26}" y="{c[1]-34}" width="52" height="20" fill="#FFFFFF"/><ellipse cx="{c[0]}" cy="{c[1]-34}" rx="26" ry="11" fill="#F7F5F2" stroke="#E6E1DA"/><circle cx="{c[0]}" cy="{c[1]-40}" r="4" fill="#8AA3EC"/>')
    o.append(I.shadow(31, 1.5, 6, 3.4)); o.append(I.box(31, 1.5, 0, 6, 3.4, 2.6, "#E7E2DC"))
    o.append(I.box(31.6, 2.1, 2.6, 2.0, 2.0, 1.6, "#FFFFFF")); o.append(I.box(34.2, 2.4, 2.6, 1.6, 1.6, 1.2, "#FFFFFF"))
    # back door + rider
    o.append(I.faceY(38.5, 42.5, 0, 0, 6.4, "#E1DBD3"))
    # divider + counter
    o.append(I.box(0, 17, 0, 12, 0.8, 2.4, "#E9E5E0")); o.append(I.box(32, 17, 0, 12, 0.8, 2.4, "#E9E5E0"))
    o.append(I.shadow(14, 17, 16, 2.6)); o.append(I.box(14, 17, 0, 16, 2.6, 3.2, "#E4DFD9", top="#FBFAF8"))
    o.append(I.box(20, 17.6, 3.2, 2.2, 1.0, 0.3, "#3B3740")); o.append(I.box(20.4, 17.8, 3.5, 1.4, 0.4, 1.6, "#3B3740"))
    o.append(I.faceY(20.5, 21.7, 18.2, 3.7, 4.9, "#A9BCF3"))
    # pickup shelf + bench
    o.append(I.shadow(33, 18.4, 10, 1.6)); o.append(I.box(33, 18.4, 0, 10, 1.6, 4.4, "#E7E2DC"))
    for bx in (33.6, 36.2, 38.8):
        o.append(I.box(bx, 18.7, 4.4, 2.0, 1.2, 1.4, "#FFFFFF"))
        o.append(I.faceY(bx + 0.9, bx + 1.1, 19.9, 4.4, 5.8, "#6683E0"))
    o.append(I.shadow(0.6, 22, 2.2, 11)); o.append(I.box(0.6, 22, 0, 2.2, 11, 1.5, "#E3DDD5"))

    # rounded figures
    def fig(X, Y, body="#FFFFFF", skin="#E8C9AE", kind="cust", ring=None, cls="bob"):
        x, y = P(X, Y)
        s = [f'<g class="{cls}">']
        s.append(f'<ellipse cx="{x}" cy="{y}" rx="22" ry="9" fill="#3A3530" opacity="0.07"/>')
        if ring:
            s.append(f'<ellipse cx="{x}" cy="{y}" rx="26" ry="11" fill="none" stroke="{ring}" stroke-width="2.5"/>')
        s.append(f'<rect x="{x-14}" y="{y-44}" width="28" height="42" rx="14" fill="{body}" stroke="#E2DCD4"/>')
        s.append(f'<circle cx="{x}" cy="{y-58}" r="14" fill="{skin}"/>')
        s.append(f'<circle cx="{x-5}" cy="{y-58}" r="1.8" fill="#3B3740"/><circle cx="{x+5}" cy="{y-58}" r="1.8" fill="#3B3740"/>')
        if kind == "chef":
            s.append(f'<rect x="{x-12}" y="{y-84}" width="24" height="16" rx="8" fill="#FFFFFF" stroke="#E2DCD4"/>')
        if kind == "rider":
            s.append(f'<path d="M{x-15} {y-58} A15 15 0 0 1 {x+15} {y-58} Z" fill="#24398A"/>')
        if kind == "deco":
            s.append(f'<path d="M{x-14} {y-62} A14 14 0 0 1 {x+14} {y-62} Z" fill="#8AA3EC"/>')
        if kind == "box":
            s.append(f'<rect x="{x-16}" y="{y-34}" width="32" height="20" rx="4" fill="#FFFFFF" stroke="#D9D3CB"/><rect x="{x-1}" y="{y-34}" width="2" height="20" fill="#6683E0"/>')
        s.append('</g>')
        return "".join(s)

    o.append(fig(12, 8, body="#FFFFFF", skin="#D9B08C", kind="chef", ring=IND["baking"][0], cls="bob2"))
    o.append(fig(25.5, 8, body="#FFFFFF", skin="#EBCDB3", kind="deco", ring=IND["decorating"][0], cls="bob2"))
    o.append(fig(40.5, 7.5, body="#E9EEFB", skin="#B98763", kind="rider", ring=IND["delivery"][0]))
    for i, Y in enumerate((23.5, 26.8, 30.1)):
        o.append(fig(4.6, Y, body=("#EFEBE6", "#E6EBF8", "#F1EDE8")[i], skin=("#EBCDB3", "#C99B78", "#F1D7C0")[i], ring=IND["ready"][0]))
    o.append(f'<g style="animation: walkA 12s linear infinite">{fig(22, 22.8, body="#E6EBF8", skin="#C99B78", ring=IND["new"][0], cls="bob2")}</g>')
    o.append(f'<g style="animation: leaveA 12s linear infinite">{fig(35, 23.6, body="#F1EDE8", skin="#EBCDB3", kind="box", ring=IND["done"][0], cls="bob2")}</g>')
    # badges
    for (X, Y, Z, k, lab, sw) in [(0.2, 6.5, 8.6, "confirmed", None, False), (12, 8, 6.8, "baking", None, True),
                                   (25.5, 8, 6.8, "decorating", None, False), (40.5, 7.5, 6.8, "delivery", "Out", False),
                                   (22, 22.8, 6.8, "new", "New order", False), (38, 19, 7.6, "ready", None, True),
                                   (38, 31, 2.5, "done", None, True)]:
        x, y = P(X, Y, Z)
        o.append(badge_svg(x, y, k, lab, sw, line="#E4E0DA"))
    # order tickets on left wall (as small cards)
    for i, Y in enumerate((3, 5, 7)):
        o.append(I.faceX(0, Y, Y + 1.5, 4.4, 6.4, "#FFFFFF"))
        o.append(I.faceX(0, Y, Y + 1.5, 6.0, 6.4, "#8AA3EC"))
    e = P(22, 36)
    o.append(f'<text x="{e[0]}" y="{e[1]+30}" font-size="13" fill="#8A827A" text-anchor="middle">Entrance</text>')
    o.append('</svg>')
    return "".join(o)


CSS_A = """@keyframes walkA{0%{transform:translate(-160px,94px);opacity:0}6%{opacity:1}38%,92%{transform:translate(0,0);opacity:1}100%{opacity:0}}
@keyframes leaveA{0%,45%{transform:translate(0,0);opacity:1}88%{transform:translate(-160px,94px);opacity:1}100%{transform:translate(-180px,104px);opacity:0}}"""


# =============================================================== B · ARCHITECT'S PLAN
def scene_b():
    o = []
    INK, MUTE, FILL = "#2A2E38", "#8C919C", "#F2F2EF"
    o.append(f'<svg width="1122" height="866" viewBox="0 0 1122 866" role="img" aria-label="Top-down architectural floor plan of the bakery with orders moving along routes" font-family="IBM Plex Sans, sans-serif">')
    # grid paper
    o.append('<defs><pattern id="gp" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="#ECECE8" stroke-width="1"/></pattern>'
             '<pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="8" stroke="#C9CBD1" stroke-width="1.2"/></pattern></defs>')
    o.append('<rect width="1122" height="866" fill="url(#gp)"/>')
    L, T, R, B = 70, 60, 1052, 806
    # outer walls (thick) with openings
    o.append(f'<path d="M{L} {T} H{R} V{B} H600 M480 {B} H{L} Z" fill="none" stroke="{INK}" stroke-width="10" stroke-linejoin="miter"/>')
    o.append(f'<rect x="{L}" y="{T}" width="{R-L}" height="{B-T}" fill="#FFFFFF" opacity="0.6"/>')
    o.append(f'<path d="M{L} {T} H{R} V{B} H600 M480 {B} H{L} V{T}" fill="none" stroke="{INK}" stroke-width="10"/>')
    # back door opening on right wall + swing
    o.append(f'<rect x="{R-6}" y="150" width="12" height="80" fill="#FFFFFF"/>')
    o.append(f'<path d="M{R} 150 A80 80 0 0 0 {R-80} 230" fill="none" stroke="{MUTE}" stroke-width="1.2"/><line x1="{R}" y1="150" x2="{R-80}" y2="150" stroke="{MUTE}" stroke-width="1.2"/>')
    o.append(f'<text x="{R-18}" y="140" font-size="12" fill="{MUTE}" text-anchor="end">Back door</text>')
    # entrance swing
    o.append(f'<path d="M480 {B} A120 120 0 0 1 600 {B-120}" fill="none" stroke="{MUTE}" stroke-width="1.2"/><line x1="600" y1="{B}" x2="600" y2="{B-120}" stroke="{MUTE}" stroke-width="1.2"/>')
    o.append(f'<text x="540" y="{B+30}" font-size="12" fill="{MUTE}" text-anchor="middle">Entrance</text>')
    # partition with pass
    o.append(f'<path d="M{L} 400 H330 M760 400 H{R}" stroke="{INK}" stroke-width="6"/>')
    # zone labels
    o.append(f'<text x="{L+22}" y="380" font-size="13" font-weight="600" fill="{MUTE}" letter-spacing="0.08em">KITCHEN</text>')
    o.append(f'<text x="{L+22}" y="{B-22}" font-size="13" font-weight="600" fill="{MUTE}" letter-spacing="0.08em">FRONT OF SHOP</text>')

    def furn(x, y, w, h, label, hatch=False, rx=4):
        s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{"url(#hatch)" if hatch else FILL}" stroke="{INK}" stroke-width="1.5"/>'
        if label:
            s += f'<text x="{x+10}" y="{y+h-10}" font-size="13" fill="{INK}">{label}</text>'
        return s
    # order rail (wall-mounted) on left wall
    o.append(f'<line x1="{L+14}" y1="120" x2="{L+14}" y2="300" stroke="{INK}" stroke-width="3"/>')
    for i, yy in enumerate((132, 182, 232)):
        o.append(f'<rect x="{L+20}" y="{yy}" width="34" height="42" rx="3" fill="#FFFFFF" stroke="{INK}" stroke-width="1.2"/><rect x="{L+20}" y="{yy}" width="34" height="8" rx="2" fill="#8AA3EC"/>')
    o.append(f'<text x="{L+22}" y="322" font-size="13" fill="{INK}">Order rail</text>')
    # oven
    o.append(furn(240, T + 10, 150, 96, "Oven", hatch=True))
    o.append(f'<rect class="glow" x="262" y="{T+28}" width="106" height="60" rx="3" fill="#F5D9B8" stroke="{INK}" stroke-width="1"/>')
    # decorating table + cake (top view)
    o.append(furn(470, T + 10, 190, 96, "Decorating"))
    o.append(f'<circle cx="565" cy="{T+58}" r="30" fill="#FFFFFF" stroke="{INK}" stroke-width="1.5"/><circle cx="565" cy="{T+58}" r="18" fill="none" stroke="#C9CBD1"/><circle cx="565" cy="{T+58}" r="4" fill="#8AA3EC"/>')
    # packing
    o.append(furn(740, T + 10, 170, 96, "Packing"))
    for bx in (756, 812):
        o.append(f'<rect x="{bx}" y="{T+30}" width="44" height="44" rx="3" fill="#FFFFFF" stroke="{INK}" stroke-width="1.2"/><line x1="{bx+22}" y1="{T+30}" x2="{bx+22}" y2="{T+74}" stroke="#6683E0" stroke-width="2"/>')
    # counter + POS
    o.append(furn(340, 410, 410, 64, None, rx=32))
    o.append(f'<rect x="510" y="422" width="56" height="40" rx="4" fill="{INK}"/><rect x="516" y="428" width="44" height="22" rx="2" fill="#A9BCF3"/>')
    o.append(f'<text x="420" y="447" font-size="13" fill="{INK}">Counter</text>')
    # pickup shelf
    o.append(furn(800, 420, 220, 56, None))
    o.append(f'<text x="810" y="498" font-size="13" fill="{INK}">Pickup shelf</text>')
    for i, bx in enumerate((814, 864, 914)):
        o.append(f'<rect x="{bx}" y="430" width="40" height="36" rx="3" fill="#FFFFFF" stroke="{INK}" stroke-width="1.2"/><line x1="{bx+20}" y1="430" x2="{bx+20}" y2="466" stroke="#3450B0" stroke-width="2"/>')
    o.append(f'<rect x="964" y="432" width="42" height="32" rx="16" fill="#3450B0"/><text x="985" y="453" font-size="13" font-weight="700" fill="#FFFFFF" text-anchor="middle">+2</text>')
    # bench
    o.append(furn(L + 20, 520, 52, 220, None))
    for yy in range(540, 740, 24):
        o.append(f'<line x1="{L+26}" y1="{yy}" x2="{L+66}" y2="{yy}" stroke="#C9CBD1"/>')
    o.append(f'<text x="{L+46}" y="760" font-size="13" fill="{INK}" text-anchor="middle">Bench</text>')

    # routes
    def route(d):
        return f'<path class="march" d="{d}" fill="none" stroke="#B9C7F2" stroke-width="2" stroke-dasharray="3 9" stroke-linecap="round"/>'
    R1 = "M540 790 L540 500"
    R2 = "M540 405 L430 320 L150 260 L310 250 L560 250 L820 250 L900 410"
    R3 = "M900 480 L900 690 L620 780"
    o.append(route(R1)); o.append(route(R2)); o.append(route(R3)); o.append(route("M850 250 L985 320"))

    # people (top-down): shoulders + head, status ring
    def person(x, y, ring, staff=False, num=None):
        s = f'<g><circle cx="{x}" cy="{y}" r="26" fill="none" stroke="{ring}" stroke-width="2.5"/>'
        s += f'<rect x="{x-17}" y="{y-8}" width="34" height="16" rx="8" fill="{"#FFFFFF" if staff else "#DADCE3"}" stroke="{INK}" stroke-width="1.2"/>'
        s += f'<circle cx="{x}" cy="{y}" r="8.5" fill="{"#FFFFFF" if staff else "#C59B7B"}" stroke="{INK}" stroke-width="1.2"/>'
        if num is not None:
            s += f'<circle cx="{x+22}" cy="{y-22}" r="11" fill="{ring}"/><text x="{x+22}" y="{y-18}" font-size="12" font-weight="700" fill="#FFFFFF" text-anchor="middle">{num}</text>'
        return s + '</g>'
    o.append(person(315, 250, IND["baking"][0], staff=True))
    o.append(person(565, 250, IND["decorating"][0], staff=True))
    o.append(person(985, 330, IND["delivery"][0]))
    for yy in (560, 620, 680):
        o.append(person(160, yy, IND["ready"][0]))
    # moving orders: dots along routes (SMIL)
    for dur, begin, col, d in [("8s", "0s", "#A9BCF3", R1), ("10s", "0s", "#6683E0", R2), ("10s", "5s", "#4B67CC", R2), ("7s", "1s", "#8B8F99", R3)]:
        o.append(f'<circle r="9" fill="{col}" stroke="#FFFFFF" stroke-width="2"><animateMotion dur="{dur}" begin="{begin}" repeatCount="indefinite" path="{d}"/></circle>')
    o.append(person(540, 520, IND["new"][0]))
    # badges
    for (x, y, k, lab, sw) in [(110, 120, "confirmed", None, False), (315, 222, "baking", None, True), (565, 222, "decorating", None, False),
                               (985, 302, "delivery", "Out", False), (540, 492, "new", "New order", False), (910, 412, "ready", None, True),
                               (700, 760, "done", None, True)]:
        o.append(badge_svg(x, y, k, lab, sw, line="#D9DADF", ink=INK))
    o.append('</svg>')
    return "".join(o)


# =============================================================== C · REFINED VOXEL
def scene_c():
    I = Iso(500, 250, 15)
    P = I.P
    o = []
    o.append('<svg width="1122" height="866" viewBox="0 0 1122 866" role="img" aria-label="Refined voxel bakery: oak, marble and brushed steel, simple block characters" font-family="DM Sans, sans-serif">')
    OAK, MARBLE, STEEL, WALL = "#C9A47C", "#EEEBE7", "#C3C5C8", "#E7E2DC"
    o.append(I.poly([P(0, 0), P(44, 0), P(44, 17), P(0, 17)], "#EDEAE6"))
    o.append(I.poly([P(0, 17), P(44, 17), P(44, 36), P(0, 36)], "#E6D6C2"))
    for j in range(19, 36, 3):
        a, b = P(0, j), P(44, j)
        o.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="#DCCAB3" stroke-width="1"/>')
    o.append(I.poly([P(0, 36), P(44, 36), P(44, 36, -0.7), P(0, 36, -0.7)], "#D3C1AB"))
    o.append(I.poly([P(44, 0), P(44, 36), P(44, 36, -0.7), P(44, 0, -0.7)], "#C4B19A"))
    o.append(I.box(-0.8, 0, 0, 0.8, 36, 9, WALL, side=-0.04, front=-0.06))
    o.append(I.box(0, -0.8, 0, 44, 0.8, 9, WALL, side=-0.04))
    # oak shelf on back wall with jars
    o.append(I.box(16, 0, 6, 10, 1.0, 0.35, OAK))
    for X in (16.6, 18.4, 20.2, 22.0, 23.8):
        o.append(I.box(X, 0.2, 6.35, 0.9, 0.6, 1.0, "#F4F1ED"))
    # route
    def route(pts):
        d = "M" + " L".join(f"{P(x, y)[0]} {P(x, y)[1]}" for x, y in pts)
        return f'<path class="march" d="{d}" fill="none" stroke="#B9C7F2" stroke-width="2.5" stroke-dasharray="3 9" stroke-linecap="round"/>'
    o.append(route([(22, 35), (22, 22.5)]))
    o.append(route([(19, 16), (8, 10), (15, 10.5), (34, 10.5), (37, 18)]))
    # oven: steel
    o.append(I.box(9, 1, 0, 6, 3.4, 6.2, STEEL))
    o.append(I.faceY(9.8, 14.2, 4.4, 1.2, 4.8, "#4A4A4F"))
    o.append(f'<g class="glow">{I.faceY(10.2, 13.8, 4.4, 1.6, 4.4, "#F0C38E")}</g>')
    st = P(12, 2.7, 6.4)
    o.append(f'<g class="steam" fill="#FFFFFF"><rect x="{st[0]-12}" y="{st[1]}" width="10" height="10"/><rect x="{st[0]}" y="{st[1]-4}" width="12" height="12"/><rect x="{st[0]+12}" y="{st[1]}" width="8" height="8"/></g>')
    # marble decorating island on oak base
    o.append(I.box(22, 1.5, 0, 7, 3.4, 2.2, OAK)); o.append(I.box(22, 1.5, 2.2, 7, 3.4, 0.4, MARBLE, top="#F9F8F6"))
    o.append(I.box(24.6, 2.4, 2.6, 2.0, 1.6, 1.4, "#FFFFFF")); o.append(I.box(24.9, 2.6, 4.0, 1.4, 1.2, 0.9, "#FFFFFF"))
    o.append(I.box(25.4, 3.0, 4.9, 0.45, 0.45, 0.45, "#8AA3EC"))
    # packing (oak + marble)
    o.append(I.box(31, 1.5, 0, 6, 3.4, 2.2, OAK)); o.append(I.box(31, 1.5, 2.2, 6, 3.4, 0.4, MARBLE, top="#F9F8F6"))
    o.append(I.box(31.6, 2.1, 2.6, 2.0, 2.0, 1.6, "#FFFFFF")); o.append(I.faceY(32.5, 32.7, 4.1, 2.6, 4.2, "#6683E0"))
    # back door
    o.append(I.faceY(38.5, 42.5, 0, 0, 6.4, "#B9A58E")); o.append(I.faceY(38.9, 42.1, 0, 0, 6.0, "#A8937B"))
    # divider + marble counter
    o.append(I.box(0, 17, 0, 12, 0.9, 2.4, WALL)); o.append(I.box(32, 17, 0, 12, 0.9, 2.4, WALL))
    o.append(I.box(14, 17, 0, 16, 2.6, 2.8, OAK)); o.append(I.box(13.8, 16.8, 2.8, 16.4, 3.0, 0.45, MARBLE, top="#FBFAF8"))
    o.append(I.box(20, 17.6, 3.25, 2.2, 1.0, 0.3, "#34343A")); o.append(I.box(20.4, 17.8, 3.55, 1.4, 0.4, 1.6, "#34343A"))
    o.append(I.faceY(20.5, 21.7, 18.2, 3.75, 4.95, "#A9BCF3"))
    # pickup shelf oak
    o.append(I.box(33, 18.4, 0, 10, 1.6, 4.4, OAK))
    for bx in (33.6, 36.2, 38.8):
        o.append(I.box(bx, 18.7, 4.4, 2.0, 1.2, 1.4, "#FFFFFF")); o.append(I.faceY(bx + 0.9, bx + 1.1, 19.9, 4.4, 5.8, "#3450B0"))
    o.append(I.box(0.6, 22, 0, 2.2, 11, 1.4, OAK))

    # simple voxel figure (no outlines, fewer details)
    def vox(cx, cy, shirt, skin, hair, kind="cust", face="L", cls="bob"):
        s = [f'<g class="{cls}">']
        x, y = P(cx, cy)
        s.append(f'<ellipse cx="{x}" cy="{y}" rx="22" ry="9" fill="#3A3530" opacity="0.08"/>')
        if face == "L":
            s.append(I.box(cx - 0.8, cy - 0.35, 0, 1.6, 0.7, 1.0, "#55525A"))
            s.append(I.box(cx - 0.9, cy - 0.6, 1.0, 1.8, 1.2, 1.5, shirt))
            s.append(I.box(cx - 1.05, cy - 1.0, 2.5, 2.1, 2.0, 1.9, skin))
            s.append(I.faceY(cx - 0.6, cx - 0.35, cy + 1.0, 3.25, 3.6, "#2E2A33"))
            s.append(I.faceY(cx + 0.35, cx + 0.6, cy + 1.0, 3.25, 3.6, "#2E2A33"))
        else:
            s.append(I.box(cx - 0.35, cy - 0.8, 0, 0.7, 1.6, 1.0, "#55525A"))
            s.append(I.box(cx - 0.6, cy - 0.9, 1.0, 1.2, 1.8, 1.5, shirt))
            s.append(I.box(cx - 1.0, cy - 1.05, 2.5, 2.0, 2.1, 1.9, skin))
            s.append(I.faceX(cx + 1.0, cy - 0.6, cy - 0.35, 3.25, 3.6, "#2E2A33"))
            s.append(I.faceX(cx + 1.0, cy + 0.35, cy + 0.6, 3.25, 3.6, "#2E2A33"))
        if kind == "chef":
            s.append(I.box(cx - 1.05, cy - 1.0, 4.4, 2.1, 2.0, 1.1, "#FFFFFF", top="#FFFFFF"))
        elif kind == "rider":
            s.append(I.box(cx - 1.15, cy - 1.1, 4.2, 2.3, 2.2, 0.7, "#24398A"))
        elif kind == "deco":
            s.append(I.box(cx - 1.1, cy - 1.05, 4.25, 2.2, 2.1, 0.5, "#8AA3EC"))
        else:
            s.append(I.box(cx - 1.1, cy - 1.05, 4.2, 2.2, 2.1, 0.55, hair))
        if kind == "box":
            s.append(I.box(cx - 0.9, cy + 0.6, 1.4, 1.8, 1.0, 1.2, "#FFFFFF"))
        s.append('</g>')
        return "".join(s)
    o.append(vox(12, 8, "#FFFFFF", "#C9976F", None, "chef", cls="bob2"))
    o.append(vox(25.5, 8, "#E8EDFB", "#EBC8A8", None, "deco", cls="bob2"))
    o.append(vox(40.5, 7.5, "#4B67CC", "#B07F5C", None, "rider"))
    for i, Y in enumerate((23.4, 26.8, 30.2)):
        o.append(vox(4.6, Y, ("#E2DCD5", "#DCE3F7", "#EDE8E2")[i], ("#EBC8A8", "#B07F5C", "#F2D6BE")[i], ("#2F2724", "#5B4334", "#3A2E29")[i], face="R"))
    o.append(f'<g style="animation: walkA 12s linear infinite">{vox(22, 22.8, "#A9BCF3", "#C9976F", "#2F2724", cls="bob2")}</g>')
    o.append(f'<g style="animation: leaveA 12s linear infinite">{vox(35, 23.6, "#E2DCD5", "#F2D6BE", "#6B4E3B", "box", cls="bob2")}</g>')
    for i, Y in enumerate((3, 5, 7)):
        o.append(I.faceX(0, Y, Y + 1.5, 4.4, 6.4, "#FFFFFF")); o.append(I.faceX(0, Y, Y + 1.5, 6.0, 6.4, "#8AA3EC"))
    for (X, Y, Z, k, lab, sw) in [(0.2, 6.5, 8.6, "confirmed", None, False), (12, 8, 7.4, "baking", None, True),
                                   (25.5, 8, 6.8, "decorating", None, False), (40.5, 7.5, 6.8, "delivery", "Out", False),
                                   (22, 22.8, 6.8, "new", "New order", False), (38, 19, 7.6, "ready", None, True),
                                   (38, 31, 2.5, "done", None, True)]:
        x, y = P(X, Y, Z)
        o.append(badge_svg(x, y, k, lab, sw, line="#E4DFD9"))
    e = P(22, 36)
    o.append(f'<text x="{e[0]}" y="{e[1]+30}" font-size="13" fill="#8A827A" text-anchor="middle">Entrance</text>')
    o.append('</svg>')
    return "".join(o)


BOARDS = {
    "Main.dc.html": dict(title="Direction A, Porcelain", font_link="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700&display=swap",
                         body_font="Manrope, sans-serif", title_font="Manrope, sans-serif", bg="#F7F6F3", card_bg="#FFFFFF", row_bg="#FBFAF8",
                         line="#E7E3DE", ink="#26232B", muted="#7D776F", radius=28, scene=scene_a, css=CSS_A, scene_bg="#FBFAF8"),
    "Plan.dc.html": dict(title="Direction B, Architect's plan", font_link="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&display=swap",
                         body_font="IBM Plex Sans, sans-serif", title_font="IBM Plex Sans, sans-serif", bg="#FAFAF8", card_bg="#FFFFFF", row_bg="#FFFFFF",
                         line="#DEDFE3", ink="#2A2E38", muted="#6E7380", radius=6, scene=scene_b, css="", scene_bg="#FFFFFF"),
    "Voxel.dc.html": dict(title="Direction C, Refined voxel", font_link="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap",
                          body_font="DM Sans, sans-serif", title_font="DM Sans, sans-serif", bg="#F4F1ED", card_bg="#FFFFFF", row_bg="#FAF8F5",
                          line="#E4DFD9", ink="#2E2A33", muted="#7F7770", radius=18, scene=scene_c, css=CSS_A, scene_bg="#FBF9F6"),
}

if __name__ == "__main__":
    ROOT = sys.argv[1]
    WHICH = sys.argv[2] if len(sys.argv) > 2 else "all"
    PROJ = os.path.join(ROOT, "project")
    os.makedirs(PROJ, exist_ok=True)
    for name, b in BOARDS.items():
        if WHICH not in ("all", name):
            continue
        html = page(b["title"], b["font_link"], b["body_font"], b["title_font"], b["bg"], b["card_bg"], b["row_bg"], b["line"],
                    b["ink"], b["muted"], b["radius"], b["scene"](), b["css"], b["scene_bg"])
        with open(os.path.join(PROJ, name), "w", encoding="utf-8") as f:
            f.write(html)
        print(name, len(html))

    if WHICH in ("all", "canvas"):
        canvas = {"v": 3, "createdOnFiles": {"v": 1, "at": "2026-12-14T06:14:00Z"}, "title": "Bakery live kitchen: 3 design directions",
                  "launch": {"view": "canvas"}, "pages": [],
                  "boards": {"Main.dc.html": {"x": 0, "y": 0, "w": 1600, "h": 1000, "title": "A. Porcelain", "radius": 0},
                             "Plan.dc.html": {"x": 1680, "y": 0, "w": 1600, "h": 1000, "title": "B. Architect's plan"},
                             "Voxel.dc.html": {"x": 3360, "y": 0, "w": 1600, "h": 1000, "title": "C. Refined voxel"}},
                  "order": ["Main.dc.html", "Plan.dc.html", "Voxel.dc.html"],
                  "notes": {"head": {"x": 0, "y": -300, "text": "Live kitchen: three calm, high-end directions", "kind": "title1", "maxW": 4960}},
                  "designSystems": []}
        with open(os.path.join(PROJ, "canvas.json"), "w", encoding="utf-8") as f:
            json.dump(canvas, f)
        print("canvas.json")
