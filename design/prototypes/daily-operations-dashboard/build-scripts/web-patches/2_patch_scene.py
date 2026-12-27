import sys, re
sys.path.insert(0, '/home/claude/proj/bakery-live-kitchen/build-scripts')
from make_directions import Iso
s = open('/home/claude/work/base2.html').read()
I = Iso(482, 178, 12.8); P = I.P
AL = -7.0; WALL = "#E7E2DC"; INK = "#2E2A33"; GREEN = "#3E9E6A"; SC = 12.8
def must(c, m): assert c, m
def tr(a, b):
    xa, ya = P(*a); xb, yb = P(*b)
    return f"translate({xb-xa:g}px,{yb-ya:g}px)"
def pts(pl): return " ".join(f"{x},{y}" for x, y in pl)

# ---------------------------------------------------------------- viewBox: room for the yard behind the stock room
s = s.replace(' viewBox="0 0 1122 866" role="img" aria-label="Refined voxel bakery in motion: cashier taking payment, chef loading the oven, decorator piping a cake, packer boxing orders, rider leaving with a delivery"', ' viewBox="0 -60 1290 996"', 1)
must('viewBox="0 -60 1290 996"' in s, "viewBox")

# ---------------------------------------------------------------- figures (own leg classes)
def vox2(cx, cy, shirt, skin, hair, cap=None, apron=False, cls="nbob"):
    o = [f'<g class="{cls}">']
    x, y = P(cx, cy)
    o.append(f'<ellipse cx="{x}" cy="{y}" rx="22" ry="9" fill="#3A3530" opacity="0.08"/>')
    o.append(f'<g class="nlA">{I.box(cx-0.8, cy-0.35, 0, 0.75, 0.7, 1.0, "#55525A")}</g><g class="nlB">{I.box(cx+0.05, cy-0.35, 0, 0.75, 0.7, 1.0, "#55525A")}</g>')
    o.append(I.box(cx-0.9, cy-0.6, 1.0, 1.8, 1.2, 1.5, shirt))
    if apron: o.append(I.faceY(cx-0.6, cx+0.6, cy+0.6, 1.05, 2.3, "#FFFFFF"))
    o.append(I.box(cx-1.05, cy-1.0, 2.5, 2.1, 2.0, 1.9, skin))
    o.append(I.faceY(cx-0.6, cx-0.35, cy+1.0, 3.25, 3.6, INK)); o.append(I.faceY(cx+0.35, cx+0.6, cy+1.0, 3.25, 3.6, INK))
    o.append(I.box(cx-1.1, cy-1.05, 4.2, 2.2, 2.1, 0.55, cap or hair))
    o.append('</g>')
    return "".join(o)
def crate_in_arms(cx, cy):
    return I.box(cx-0.9, cy+0.6, 1.4, 1.8, 1.0, 1.2, "#E6C9A1") + I.faceY(cx-0.1, cx+0.1, cy+1.6, 1.4, 2.6, "#6683E0")

# ---------------------------------------------------------------- truck (redesigned): box truck, cab at right, behind the stock room
def truck():
    o = []
    for wx in (43.4, 46.8, 51.0):
        o.append(I.box(wx, -15.1, 0, 1.6, 0.6, 1.5, "#2E2A33", top="#55525A"))
    o.append(I.box(41.0, -14.6, 1.0, 8.6, 3.4, 4.8, "#FFFFFF", top="#F4F1ED"))
    o.append(I.box(41.0, -14.6, 0.6, 8.6, 3.4, 0.4, "#9A9DA3"))                         # chassis rail
    o.append(I.faceY(41.3, 49.3, -11.2, 2.2, 2.9, "#3450B0"))                           # stripe
    o.append(I.faceY(41.5, 44.6, -11.2, 3.6, 4.8, "#E9EEFB"))                           # brand panel
    o.append(I.faceY(42.0, 44.1, -11.2, 4.0, 4.4, "#6683E0"))
    o.append(I.box(49.7, -14.5, 1.0, 2.3, 3.2, 3.0, "#6683E0"))                         # cab
    o.append(I.box(52.0, -14.3, 1.0, 1.4, 2.8, 1.5, "#6683E0"))                         # hood
    o.append(I.faceX(52.0, -14.1, -11.7, 2.6, 3.8, "#DCE6F2"))                          # windshield
    o.append(I.faceY(50.1, 51.8, -11.3, 2.6, 3.8, "#DCE6F2"))                           # side window
    o.append(I.faceX(53.4, -14.1, -11.7, 1.1, 1.9, "#4A4A4F"))                          # grille
    o.append(I.faceX(53.4, -14.1, -13.6, 1.9, 2.2, "#F6E27A")); o.append(I.faceX(53.4, -12.2, -11.7, 1.9, 2.2, "#F6E27A"))
    o.append(I.box(53.4, -14.4, 0.7, 0.5, 3.0, 0.5, "#2E2A33"))                         # bumper
    o.append(I.box(49.4, -11.0, 2.8, 0.3, 0.4, 0.8, "#2E2A33"))                         # mirror
    for wx in (43.4, 46.8, 51.0):
        o.append(I.box(wx, -11.4, 0, 1.6, 0.6, 1.5, "#2E2A33", top="#55525A"))
        o.append(I.faceY(wx+0.45, wx+1.15, -10.8, 0.45, 1.05, "#B8BBC0"))
    return "".join(o)

# ---------------------------------------------------------------- wall panels (TV + pre-order board), drawn on the left wall
def wall_panel(xp, yl, zt, content):
    x0, y0 = P(xp, yl, zt)
    return f'<g transform="translate({x0} {y0}) matrix(0.866 -0.5 0 1 0 0) scale({SC})">{content}</g>'
def T(x, y, txt, size, fill, weight=400, anchor="start", cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<text{c} x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{txt}</text>'
def R(x, y, w, h, fill, rx=0.12, stroke=None):
    st = f' stroke="{stroke}" stroke-width="0.04"' if stroke else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{st}/>'

tv_c = R(0, 0, 5.0, 2.6, "#15171F", 0.08)
tv_c += '<circle class="rblink" cx="0.34" cy="0.33" r="0.14" fill="#E5484D"/>' + T(0.58, 0.43, "LIVE", 0.32, "#FFFFFF", 700)
tv_c += T(4.75, 0.43, "1 late", 0.32, "#FF6B6B", 700, "end", "rblink")
tv_c += T(0.3, 0.98, "Today's sales", 0.27, "#A9BCF3") + T(0.3, 1.74, "$1,284", 0.82, "#FFFFFF", 700) + T(0.3, 2.28, "+12% vs last Sat", 0.27, "#6FD6A0", 600)
for i, (w, col) in enumerate(((1.7, "#6683E0"), (0.8, "#A9BCF3"), (0.6, "#A9BCF3"))):
    tv_c += R(3.0, 1.12 + i*0.46, 1.7, 0.2, "#2D3142", 0.1) + R(3.0, 1.12 + i*0.46, w, 0.2, col, 0.1)
tv_c += T(3.0, 1.0, "Best selling", 0.25, "#A9BCF3")
tv = (I.box(0, 11.0, 3.4, 0.45, 5.6, 3.2, "#2E2A33") + wall_panel(0.45, 16.3, 6.3, tv_c))
tv = f'<g class="hot" data-open="tv" role="button" tabindex="0" aria-label="Open kitchen TV stats" style="cursor:pointer">{tv}</g>'

bd_c = R(0, 0, 6.4, 3.2, "#F4F1ED", 0.06) + T(0.3, 0.62, "Pre-order board", 0.42, INK, 700) + T(6.1, 0.58, "4 pre-orders", 0.28, "#7F7770", 400, "end")
for cx, label, bg, cards in ((0.3, "Today", "#E9EEFB", 2), (2.4, "Tomorrow", "#EBE7E1", 1), (4.5, "Mon 21", "#EBE7E1", 1)):
    bd_c += R(cx, 0.88, 1.7, 2.12, bg, 0.1) + T(cx + 0.12, 1.2, label, 0.28, INK, 700)
    for k in range(cards):
        yy = 1.38 + k*0.78
        bd_c += R(cx + 0.1, yy, 1.5, 0.66, "#FFFFFF", 0.07, "#E4DFD9") + R(cx + 0.1, yy, 0.08, 0.66, "#3450B0" if label == "Today" else "#A9BCF3", 0.03)
        bd_c += R(cx + 0.3, yy + 0.16, 0.7, 0.1, "#CFD3DA", 0.04) + R(cx + 0.3, yy + 0.36, 1.1, 0.1, "#E4DFD9", 0.04)
bd = (I.box(0, 20.0, 3.0, 0.4, 6.7, 3.5, "#C9A47C") + wall_panel(0.4, 26.5, 6.3, bd_c.replace('rx="0.06"', 'rx="0.06"')))
bd = f'<g class="hot" data-open="board" role="button" tabindex="0" aria-label="Open pre-order board" style="cursor:pointer">{bd}</g>'

# ---------------------------------------------------------------- delivery bay + small bike in front of the entrance
bay = I.box(31.5, 43.2, -0.35, 13.5, 5.0, 0.35, "#E4E0DA", top="#EDEAE5")
for X in (33.0, 36.4, 39.8, 43.2):
    bay += I.poly([P(X, 43.8), P(X+0.16, 43.8), P(X+0.16, 47.6), P(X, 47.6)], "#FFFFFF")
bx0, by0 = P(0, 0)
bay += f'<g transform="translate({bx0} {by0}) matrix(0.866 0.5 -0.866 0.5 0 0) scale({SC})"><text x="33.4" y="48.0" font-size="0.8" font-weight="700" fill="#A39B93">DELIVERY BAY</text></g>'
bay += I.box(32.2, 43.4, 0, 0.25, 0.25, 2.4, "#8E9096") + I.box(31.9, 43.3, 2.4, 0.9, 0.15, 0.9, "#3450B0")
bike = (I.box(37.7, 44.0, 0, 0.8, 0.9, 0.9, "#2E2A33", top="#55525A") + I.box(37.7, 46.0, 0, 0.8, 0.9, 0.9, "#2E2A33", top="#55525A")
        + I.box(37.8, 44.2, 0.8, 0.6, 2.5, 0.45, GREEN) + I.box(37.75, 46.2, 0.9, 0.7, 0.5, 1.0, GREEN)
        + I.box(37.4, 46.2, 1.9, 1.5, 0.25, 0.2, "#55525A") + I.box(37.85, 44.9, 1.25, 0.5, 1.0, 0.25, "#55525A")
        + I.box(37.55, 43.8, 1.25, 1.1, 1.1, 1.0, "#FFFFFF") + I.faceY(37.7, 38.5, 44.9, 1.75, 2.0, GREEN))
LEFT = I.box(-0.8, 0, 0, 0.8, 42, 9, WALL, side=-0.04, front=-0.06)
must(LEFT in s, "left wall")
s = s.replace(LEFT, LEFT + tv + bd + bay + bike, 1)

# ---------------------------------------------------------------- yard + truck behind the stock room, door in the back wall
BACK = I.box(33.2, AL - 0.8, 0, 50 - 33.2, 0.8, 9, WALL, side=-0.04)
must(BACK in s, "back wall")
yard = I.box(37.0, AL - 12.5, -0.3, 17.5, 11.6, 0.3, "#DAD6D0", top="#E3DFD9")
truck_g = f'<g class="truck">{truck()}</g>'
opening = [P(40.1, AL, 0), P(45.9, AL, 0), P(45.9, AL, 6.2), P(40.1, AL, 6.2)]
backdrop = f'<polygon points="{pts(opening)}" fill="#DCE4EE"/>' + I.poly([P(40.1, AL, 0), P(45.9, AL, 0), P(45.9, AL, 1.7), P(40.1, AL, 1.7)], "#D3CFC9")
slats = ""; z = 0.0
while z < 6.2 - 0.01:
    slats += I.box(40.1, AL + 0.06, z, 5.8, 0.16, 0.5, "#D5D8DC", top="#E6E8EB"); z += 0.5
slats += I.box(40.1, AL + 0.0, -0.02, 5.8, 0.25, 0.3, "#8E9096") + I.box(42.4, AL - 0.05, 0.45, 1.2, 0.2, 0.3, "#55525A")
frame = I.box(39.6, AL - 0.1, 0, 0.5, 0.45, 6.7, "#B0B3B8") + I.box(45.9, AL - 0.1, 0, 0.5, 0.45, 6.7, "#B0B3B8") + I.box(39.6, AL - 0.1, 6.2, 6.8, 0.6, 0.7, "#A9ACB2")
door = (f'<defs><clipPath id="opn"><polygon points="{pts(opening)}"/></clipPath></defs>' + backdrop
        + f'<g clip-path="url(#opn)"><g class="truck">{truck()}</g></g>' + f'<g class="rdoor">{slats}</g>' + frame)
s = s.replace(BACK, yard + truck_g + BACK + door, 1)

# ---------------------------------------------------------------- stock room: remove the two racks behind the door, add pallet, stack, supplier and staff
def rack(RXp, w, inner):
    o = I.box(RXp, AL + 0.3, 0, w, 1.4, 5.4, "#D6D8DB")
    for Z in (0.4, 1.9, 3.4):
        o += I.box(RXp + 0.1, AL + 0.4, Z, w - 0.2, 1.2, 0.12, "#B9BCC1")
        o += inner(RXp, Z)
    return o
def inner2(RXp, Z):
    return I.box(RXp + 0.2, AL + 0.5, Z + 0.12, 1.0, 0.9, 0.9, "#EDE5D8") + I.box(RXp + 1.4, AL + 0.5, Z + 0.12, 0.9, 0.9, 0.7, "#F4F1ED") + I.box(RXp + 2.5, AL + 0.5, Z + 0.12, 0.8, 0.9, 1.0, "#E6C9A1")
def inner3(RXp, Z): return I.box(44.3, AL + 0.5, Z + 0.12, 1.6, 0.9, 0.8, "#DCE3F7")
for RXp, w, fn in ((39.4, 3.6, inner2), (44.0, 2.4, inner3)):
    r = rack(RXp, w, fn); must(r in s, f"rack {RXp}"); s = s.replace(r, "", 1)

D = (43.0, -6.2); PS = (44.6, -3.6); C0 = (41.8, -1.6); PK = (42.7, -2.3); SK = (40.8, -4.2)
interior = ""
sup = vox2(D[0], D[1], "#6683E0", "#B07F5C", "#2F2724", cap="#3450B0")
interior += f'<g class="sup">{sup}<g class="supcarry">{crate_in_arms(*D)}</g></g>'
interior += I.box(43.6, -3.0, 0, 2.8, 1.8, 0.3, "#C9A47C")
interior += f'<g class="pc1">{I.box(43.8, -2.8, 0.3, 1.2, 1.2, 1.0, "#E6C9A1")}</g><g class="pc2">{I.box(45.1, -2.8, 0.3, 1.2, 1.2, 1.0, "#EDE5D8")}</g>'
interior += f'<g class="sk1">{I.box(40.0, -6.4, 0, 1.5, 1.2, 1.0, "#E6C9A1")}</g><g class="sk2">{I.box(40.1, -6.35, 1.0, 1.3, 1.1, 1.0, "#EDE5D8")}</g>'
clerk = vox2(C0[0], C0[1], "#8FB9A8", "#E2B48C", "#4A3A32", apron=True)
interior += f'<g class="clerk">{clerk}<g class="clcarry">{crate_in_arms(*C0)}</g></g>'
must('<g class="mv-chef">' in s, "chef marker")
s = s.replace('<g class="mv-chef">', interior + '<g class="mv-chef">', 1)

# ---------------------------------------------------------------- cashier: +$45 above the head
s = s.replace('<text x="450" y="314" font-size="14" font-weight="700" fill="#2F7D52" text-anchor="middle">+$45</text>', '<text x="546" y="336" font-size="14" font-weight="700" fill="#2F7D52" text-anchor="middle">+$45</text>', 1)
must('x="546" y="336"' in s, "paid text")

# ---------------------------------------------------------------- pre-orders leave the tables (only today's stay)
for k in ("#1058", "#1061"):
    i = s.index(">" + k + "</text>")
    g0 = s.rindex('<g data-tap="1" style="cursor: pointer">', 0, i)
    g1 = s.index("</g></g>", i) + len("</g></g>")
    s = s[:g0] + s[g1:]

# ---------------------------------------------------------------- CSS (animations)
css = f"""
@keyframes nlA{{0%{{transform:translateY(0)}}100%{{transform:translateY(-2.5px)}}}}@keyframes nlB{{0%{{transform:translateY(-2.5px)}}100%{{transform:translateY(0)}}}}
.nlA{{animation:nlA .5s ease-in-out infinite alternate}}.nlB{{animation:nlB .5s ease-in-out infinite alternate}}
.nbob{{animation:bob 1.1s ease-in-out infinite}}
@keyframes rdoor{{0%,8%{{transform:scaleY(1)}}16%,80%{{transform:scaleY(.1)}}90%,100%{{transform:scaleY(1)}}}}
.rdoor{{transform-box:fill-box;transform-origin:50% 0;animation:rdoor 12s ease-in-out infinite}}
@keyframes truckin{{0%{{transform:translate(110px,64px)}}9%,88%{{transform:translate(0,0)}}100%{{transform:translate(110px,64px)}}}}
.truck{{animation:truckin 12s ease-in-out infinite}}
@keyframes sup{{0%,12%{{transform:translate(0,0);opacity:0}}14%{{transform:translate(0,0);opacity:1}}28%,31%{{transform:{tr(D,PS)}}}45%,47%{{transform:translate(0,0)}}61%,64%{{transform:{tr(D,PS)}}}78%{{transform:translate(0,0);opacity:1}}80%,100%{{transform:translate(0,0);opacity:0}}}}
.sup{{opacity:0;animation:sup 12s linear infinite}}
@keyframes supcarry{{0%,13%{{opacity:0}}14%,30.9%{{opacity:1}}31%,46.9%{{opacity:0}}47%,63.9%{{opacity:1}}64%,100%{{opacity:0}}}}
.supcarry{{opacity:0;animation:supcarry 12s linear infinite}}
@keyframes clerk{{0%,32%{{transform:translate(0,0)}}36%,38%{{transform:{tr(C0,PK)}}}50%,52%{{transform:{tr(C0,SK)}}}58%,64%{{transform:translate(0,0)}}66%,68%{{transform:{tr(C0,PK)}}}80%,82%{{transform:{tr(C0,SK)}}}90%,100%{{transform:translate(0,0)}}}}
.clerk{{animation:clerk 12s linear infinite}}
@keyframes clcarry{{0%,37.9%{{opacity:0}}38%,51.9%{{opacity:1}}52%,67.9%{{opacity:0}}68%,81.9%{{opacity:1}}82%,100%{{opacity:0}}}}
.clcarry{{opacity:0;animation:clcarry 12s linear infinite}}
@keyframes pc1{{0%,30.9%{{opacity:0}}31%,37.9%{{opacity:1}}38%,100%{{opacity:0}}}}@keyframes pc2{{0%,63.9%{{opacity:0}}64%,67.9%{{opacity:1}}68%,100%{{opacity:0}}}}
.pc1{{opacity:0;animation:pc1 12s linear infinite}}.pc2{{opacity:0;animation:pc2 12s linear infinite}}
@keyframes sk1{{0%,51.9%{{opacity:0}}52%,94%{{opacity:1}}97%,100%{{opacity:0}}}}@keyframes sk2{{0%,81.9%{{opacity:0}}82%,94%{{opacity:1}}97%,100%{{opacity:0}}}}
.sk1{{opacity:0;animation:sk1 12s linear infinite}}.sk2{{opacity:0;animation:sk2 12s linear infinite}}
@keyframes rblink{{0%,49%{{opacity:1}}50%,100%{{opacity:.08}}}}
.rblink{{animation:rblink 1s steps(1) infinite}}
.hot:hover{{filter:brightness(1.06)}}
@media (prefers-reduced-motion: reduce){{.sup,.supcarry,.clcarry,.pc1,.pc2,.sk1,.sk2{{opacity:0}}}}
"""
must("</style>" in s, "style")
i = s.index("</style>")
s = s[:i] + css + s[i:]
# the reduced-motion rule from before already sets animation:none; keep it last so it wins
s = s.replace("@media (prefers-reduced-motion: reduce){*,*::before,*::after{animation:none!important;transition:none!important}.paid{opacity:0}}", "", 1)
s = s.replace("</style>", "@media (prefers-reduced-motion: reduce){*,*::before,*::after{animation:none!important;transition:none!important}.paid{opacity:0}}</style>", 1)

open('/home/claude/work/patched2.html', 'w').write(s)
print("scene ok", len(s))
