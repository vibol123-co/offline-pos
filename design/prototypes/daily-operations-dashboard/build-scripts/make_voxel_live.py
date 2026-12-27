#!/usr/bin/env python3
"""Direction C, refined voxel, with more action: billing, decorating, baking, packing, mixer, coffee."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from make_directions import Iso, IND, NAMES, COUNTS, SWAP, badge_svg, chips, panel, shade  # noqa: E402

IND["delivery"] = ("#3E9E6A", "#FFFFFF")   # delivery shown in green
GREEN, GREEN_D = "#3E9E6A", "#2F7D52"
LATE = "#141B45"            # late pickups: the darkest indigo

# Order details shown when a pill, table tag or row is tapped. Customers appear as initials only.
ORDERS = {
    "1052": ["#1052 Wedding cake", "Late 3 min", LATE, "Customer S.K.", "2 tiers, vanilla and pandan", "Note: no nuts, gold leaf", "Pickup 15:00 at table 1", "Deposit $40 paid by KHQR"],
    "1055": ["#1055 Birthday cake", "Today 17:30", "#24398A", "Customer D.P.", "1 tier, chocolate and Kampot pepper", "Note: candles, message Happy 30th", "Pickup 17:30 at table 2", "Deposit $20 paid in cash"],
    "1058": ["#1058 Fruit tart", "Tomorrow 10:00", "#6683E0", "Customer R.C.", "Mango and passion fruit, 24 cm", "Note: less sugar", "Pickup at table 3", "Paid in full, $28"],
    "1061": ["#1061 Celebration cake", "Sat 20 Dec", "#6683E0", "Customer L.V.", "2 tiers, lychee and rose", "Note: gold number 50", "Pickup at table 4", "Deposit $50 paid by KHQR"],
    "1048": ["#1048 2-tier birthday cake", "New", "#C9D4F5", "Customer M.R.", "Chocolate and salted caramel", "Note: name in gold", "Pickup 18:00 at the counter", "Paid $45 by KHQR"],
    "1044": ["#1044 Kampot pepper caramel", "Baking", "#6683E0", "Customer T.N.", "Single tier, 20 cm", "Note: none", "Pickup 16:30 at the counter", "Paid $32 by KHQR"],
    "1042": ["#1042 Rose wedding cake", "Decorating", "#3450B0", "Customer A.H.", "3 tiers, rose and lychee", "Note: fresh roses on top", "Delivery 17:00", "Deposit $60 paid by KHQR"],
    "1038": ["#1038 Mondulkiri honey tart", "Ready", "#24398A", "Customer S.O.", "6 slices, honey and walnut", "Note: gift box", "Pickup now at the shelf", "Paid $18 in cash"],
}


OAK, MARBLE, STEEL, WALL = "#C9A47C", "#EEEBE7", "#C3C5C8", "#E7E2DC"
INK = "#2E2A33"
RX, RY = 50, 42            # room size in voxels (bigger map)
OX, OY, SC = 482, 178, 12.8
AL = -7.0                  # stock room alcove depth (behind the kitchen)
ISO = Iso(OX, OY, SC)


def path_kf(name, pts, cycle):
    """Keyframes moving a group from its base (first point) through (t, X, Y) waypoints."""
    bx, by = ISO.P(pts[0][1], pts[0][2])
    fr = []
    for t, X, Y in pts:
        x, y = ISO.P(X, Y)
        fr.append(f"{t / cycle * 100:.2f}%{{transform:translate({x - bx}px,{y - by}px)}}")
    return f"@keyframes {name}{{{''.join(fr)}}}"


def win_kf(name, wins, cycle):
    """Opacity 1 inside each (t0, t1) window, 0 elsewhere."""
    fr = ["0%{opacity:0}"]
    for a, b in wins:
        fr.append(f"{max(a / cycle * 100 - 0.01, 0):.2f}%{{opacity:0}}{a / cycle * 100:.2f}%{{opacity:1}}{b / cycle * 100:.2f}%{{opacity:1}}{min(b / cycle * 100 + 0.01, 100):.2f}%{{opacity:0}}")
    fr.append("100%{opacity:0}")
    return f"@keyframes {name}{{{''.join(fr)}}}"


def walk_windows(pts):
    """Time windows (s) in which a path_kf route is actually moving."""
    w = []
    for (t0, x0, y0), (t1, x1, y1) in zip(pts, pts[1:]):
        if (x0, y0) != (x1, y1) and t1 - t0 > 0.05:
            if w and abs(w[-1][1] - t0) < 1e-6:
                w[-1] = (w[-1][0], t1)
            else:
                w.append((t0, t1))
    return w


def step_css(scope, windows, cycle):
    """Legs lift in turn and the body bounces, only inside the moving windows."""
    H = 0.1                      # one leg lift every 0.4 s, alternating
    A, B, Y = ["0%{transform:translateY(0)}"], ["0%{transform:translateY(0)}"], ["0%{transform:translateY(0)}"]
    for a, b in windows:
        n = int((b - a) / H)
        for k in range(n + 1):
            pc = f"{(a + k * H) / cycle * 100:.3f}%"
            A.append(f"{pc}{{transform:translateY({-6 if k % 4 == 1 else 0}px)}}")
            B.append(f"{pc}{{transform:translateY({-6 if k % 4 == 3 else 0}px)}}")
            Y.append(f"{pc}{{transform:translateY({-2.5 if k % 2 == 1 else 0}px)}}")
        if (a + n * H) < b - 1e-6:
            pc = f"{b / cycle * 100:.3f}%"
            for L in (A, B, Y):
                L.append(f"{pc}{{transform:translateY(0)}}")
    for L in (A, B, Y):
        L.append("100%{transform:translateY(0)}")
    k = scope.replace("-", "")
    return (f"@keyframes sa{k}{{{''.join(A)}}}@keyframes sb{k}{{{''.join(B)}}}@keyframes sy{k}{{{''.join(Y)}}}"
            f".{scope} .lgA{{animation:sa{k} {cycle}s linear infinite}}.{scope} .lgB{{animation:sb{k} {cycle}s linear infinite}}"
            f".{scope}>.bob,.{scope}>.bob2{{animation:sy{k} {cycle}s linear infinite}}")


# Main board (12 s loop): cashier posts the ticket after payment; rider takes a box from the shelf and leaves by the entrance
R_CASH = [(0, 21, 15.2), (7.4, 21, 15.2), (8.2, 12, 12.5), (8.8, 3.0, 10.2), (9.2, 3.0, 10.2), (9.9, 12, 12.5), (10.6, 21, 15.2), (12, 21, 15.2)]
R_RIDER = [(0, 30.5, 39.5), (4.4, 30.5, 39.5), (5.0, 31, 22.8), (5.6, 36.5, 22.4), (6.2, 36.5, 22.4), (6.8, 31, 23.2), (8.0, 27, 44), (9.9, 27, 44), (9.91, 30.5, 39.5), (12, 30.5, 39.5)]
R_WALK = [(0, 26, 44), (4.56, 22, 22.8), (12, 22, 22.8)]
R_LEAVE = [(0, 35, 23.6), (5.4, 35, 23.6), (6.6, 31, 24.2), (10.6, 27, 44), (12, 27, 44)]
MAIN_MOVE = (path_kf("mvcash", R_CASH, 12)
             + win_kf("ccash", [(7.4, 8.8)], 12)
             + path_kf("mvrider", R_RIDER, 12)
             + win_kf("crider", [(6.0, 8.4)], 12)
             + "@keyframes rfade{0%,68%{opacity:1}70%,82%{opacity:0}92%,100%{opacity:1}}"
             + ".mv-cash{animation:mvcash 12s linear infinite}.carry-cash{animation:ccash 12s linear infinite}.carry-rider{animation:crider 12s linear infinite}"
             + ".mv-rider{animation:mvrider 12s linear infinite,rfade 12s linear infinite}"
             + path_kf("walkA", R_WALK, 12)
             + path_kf("leaveA", R_LEAVE, 12)
             + "@keyframes walkO{0%{opacity:0}6%,92%{opacity:1}100%{opacity:0}}@keyframes leaveO{0%,84%{opacity:1}94%,100%{opacity:0}}"
             + ".walk{animation:walkA 12s linear infinite,walkO 12s linear infinite}.leave{animation:leaveA 12s linear infinite,leaveO 12s linear infinite}"
             + step_css("mv-cash", walk_windows(R_CASH), 12) + step_css("mv-rider", walk_windows(R_RIDER), 12)
             + step_css("walk", walk_windows(R_WALK), 12) + step_css("leave", walk_windows(R_LEAVE), 12))

CSS = """@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}@keyframes livedot{0%,100%{opacity:1}50%{opacity:.25}}
@keyframes steam{0%{transform:translateY(0) scale(.6);opacity:0}25%{opacity:.7}100%{transform:translateY(-40px) scale(1.3);opacity:0}}
@keyframes swapA{0%,49%{opacity:1}50%,100%{opacity:0}}@keyframes swapB{0%,49%{opacity:0}50%,100%{opacity:1}}@keyframes pop{0%,48%,58%,100%{transform:scale(1)}52%{transform:scale(1.12)}}
@keyframes march{to{stroke-dashoffset:-24}}@keyframes glow{0%,100%{opacity:.5}50%{opacity:1}}@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}
@keyframes tap{0%,100%{transform:translateY(0)}50%{transform:translate(2px,4px)}}@keyframes pipe{0%,100%{transform:translate(0,0)}25%{transform:translate(6px,3px)}50%{transform:translate(10px,-1px)}75%{transform:translate(4px,-4px)}}
@keyframes tray{0%,20%{transform:translate(0,0);opacity:1}45%{transform:translate(26px,-16px);opacity:0}55%{transform:translate(26px,-16px);opacity:0}80%,100%{transform:translate(0,0);opacity:1}}
@keyframes receipt{0%,40%{transform:scaleY(0)}52%,78%{transform:scaleY(1)}84%,100%{transform:scaleY(0)}}@keyframes paid{0%,48%{opacity:0;transform:translateY(8px)}54%,80%{opacity:1;transform:translateY(0)}86%,100%{opacity:0}}
@keyframes rosette{0%,8%{opacity:0;transform:scale(.3)}16%,88%{opacity:1;transform:scale(1)}96%,100%{opacity:0}}@keyframes sprinkle{0%{transform:translateY(-12px);opacity:0}30%{opacity:1}100%{transform:translateY(4px);opacity:0}}
@keyframes lid{0%,30%,100%{transform:scaleY(1)}45%,80%{transform:scaleY(.15)}}@keyframes stack{0%,60%{opacity:0;transform:translateY(-10px)}70%,100%{opacity:1;transform:translateY(0)}}
@keyframes whisk{0%,100%{transform:translateX(-3px)}50%{transform:translateX(3px)}}@keyframes phone{0%,100%{opacity:.55}50%{opacity:1}}@keyframes sway{0%,100%{transform:rotate(-3deg)}50%{transform:rotate(3deg)}}
@keyframes walkA{0%{transform:translate(-160px,94px);opacity:0}6%{opacity:1}38%,92%{transform:translate(0,0);opacity:1}100%{opacity:0}}
@keyframes leaveA{0%,45%{transform:translate(0,0);opacity:1}88%{transform:translate(-160px,94px);opacity:1}100%{transform:translate(-180px,104px);opacity:0}}
@keyframes ride{0%,55%{transform:translate(0,0);opacity:1}75%{transform:translate(70px,-60px);opacity:0}76%{transform:translate(0,0);opacity:0}88%,100%{opacity:1}}
.bob{animation:bob 1.6s ease-in-out infinite}.bob2{animation:bob 1.1s ease-in-out infinite}.livedot{animation:livedot 1.4s ease-in-out infinite}.march{animation:march 1.4s linear infinite}.glow{animation:glow 2s ease-in-out infinite}
.steam>*{animation:steam 2.6s ease-out infinite;opacity:0}.steam>*:nth-child(2){animation-delay:.9s}.steam>*:nth-child(3){animation-delay:1.8s}
.numA{animation:swapA 12s steps(1) infinite}.numB{animation:swapB 12s steps(1) infinite}.pop{transform-box:fill-box;transform-origin:50% 100%;animation:pop 12s ease-in-out infinite}
.tap{animation:tap .5s ease-in-out infinite}.pipe{animation:pipe 1.6s ease-in-out infinite}.tray{animation:tray 6s ease-in-out infinite}.blink{animation:blink 1s steps(1) infinite}
.receipt{transform-box:fill-box;transform-origin:50% 100%;animation:receipt 12s ease-out infinite}.paid{animation:paid 12s ease-out infinite}
.ros{transform-box:fill-box;transform-origin:center;animation:rosette 6s ease-out infinite both}.spr{animation:sprinkle 1.2s ease-in infinite}
.lid{transform-box:fill-box;transform-origin:50% 100%;animation:lid 4s ease-in-out infinite}.stack{animation:stack 12s ease-out infinite}.whisk{animation:whisk .25s linear infinite}
.phone{animation:phone 1.8s ease-in-out infinite}.leaf{transform-box:fill-box;transform-origin:50% 100%;animation:sway 3.2s ease-in-out infinite}.walk{animation:walkA 12s linear infinite}.leave{animation:leaveA 12s linear infinite}.ride{animation:ride 12s ease-in-out infinite}"""
CSS = CSS + "@keyframes alert{0%{transform:scale(.85);opacity:.9}100%{transform:scale(1.25);opacity:0}}@keyframes adot{0%,100%{opacity:1}50%{opacity:.2}}.alert{transform-box:fill-box;transform-origin:center;animation:alert 1.6s ease-out infinite}.alert-dot{animation:adot 1s steps(1) infinite}"
CSS_MAIN = CSS + MAIN_MOVE


def scene(journey=False):
    I = ISO
    P = I.P
    o = ['<svg width="1122" height="866" viewBox="0 0 1122 866" role="img" aria-label="Refined voxel bakery in motion: cashier taking payment, chef loading the oven, decorator piping a cake, packer boxing orders, rider leaving with a delivery" font-family="DM Sans, sans-serif">']
    add = o.append

    # --- floors + walls
    add(I.poly([P(0, 0), P(RX, 0), P(RX, 17), P(0, 17)], "#EDEAE6"))
    add(I.poly([P(0, 17), P(RX, 17), P(RX, RY), P(0, RY)], "#E6D6C2"))
    for j in range(19, RY, 3):
        a, b = P(0, j), P(RX, j)
        add(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="#DCCAB3" stroke-width="1"/>')
    add(I.poly([P(0, RY), P(RX, RY), P(RX, RY, -0.7), P(0, RY, -0.7)], "#D3C1AB"))
    add(I.poly([P(RX, 0), P(RX, RY), P(RX, RY, -0.7), P(RX, 0, -0.7)], "#C4B19A"))
    add(I.box(-0.8, 0, 0, 0.8, RY, 9, WALL, side=-0.04, front=-0.06))
    add(I.poly([P(34, AL), P(RX, AL), P(RX, 0), P(34, 0)], "#E3E5E9"))
    for X in range(36, RX, 2):
        a, b = P(X, AL), P(X, 0)
        add(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="#D8DBE0" stroke-width="1"/>')
    add(I.poly([P(RX, AL), P(RX, 0), P(RX, 0, -0.7), P(RX, AL, -0.7)], "#C4B19A"))
    add(I.box(0, -0.8, 0, 34, 0.8, 9, WALL, side=-0.04))
    add(I.box(33.2, AL - 0.8, 0, RX - 33.2, 0.8, 9, WALL, side=-0.04))
    add(I.box(33.2, AL, 0, 0.8, -AL - 0.8, 9, WALL, side=-0.06, front=-0.02))
    # wall shelf with jars + wall clock
    add(I.box(16, 0, 6, 10, 1.0, 0.35, OAK))
    for X in (16.6, 18.4, 20.2, 22.0, 23.8):
        add(I.box(X, 0.2, 6.35, 0.9, 0.6, 1.0, "#F4F1ED"))
    ck = P(29, 0, 7.3)
    add(f'<ellipse cx="{ck[0]}" cy="{ck[1]}" rx="16" ry="18" fill="#FFFFFF" stroke="#D5CEC6"/><line x1="{ck[0]}" y1="{ck[1]}" x2="{ck[0]}" y2="{ck[1]-11}" stroke="{INK}" stroke-width="2"/><line x1="{ck[0]}" y1="{ck[1]}" x2="{ck[0]+8}" y2="{ck[1]+2}" stroke="{INK}" stroke-width="2"/>')

    def route(pts):
        d = "M" + " L".join(f"{P(x, y)[0]} {P(x, y)[1]}" for x, y in pts)
        return f'<path class="march" d="{d}" fill="none" stroke="#B9C7F2" stroke-width="2.5" stroke-dasharray="3 9" stroke-linecap="round"/>'
    add(route([(26, 41), (22, 23)]))
    add(route([(19, 16), (8, 10), (15, 10.5), (34, 10.5), (37, 18)]))

    # --- order tickets on left wall
    for Y in (3, 5, 7):
        add(I.faceX(0, Y, Y + 1.5, 4.4, 6.4, "#FFFFFF")); add(I.faceX(0, Y, Y + 1.5, 6.0, 6.4, "#8AA3EC"))

    # --- prep bench with stand mixer + flour sacks (left of oven)
    add(I.box(1.5, 1.2, 0, 5.8, 3.2, 2.4, OAK)); add(I.box(1.5, 1.2, 2.4, 5.8, 3.2, 0.35, MARBLE, top="#F9F8F6"))
    add(I.box(2.4, 1.8, 2.75, 1.6, 1.4, 0.5, "#DDE3F4"))            # mixer base
    add(I.box(2.4, 1.8, 3.25, 0.6, 1.4, 2.2, "#DDE3F4"))            # column
    add(I.box(2.4, 1.8, 5.2, 2.6, 1.4, 0.8, "#DDE3F4"))             # head
    add(I.box(3.4, 2.0, 3.25, 1.3, 1.0, 1.1, STEEL))                # bowl
    wk = P(4.05, 2.5, 4.55)
    add(f'<g class="whisk"><rect x="{wk[0]-2}" y="{wk[1]-12}" width="4" height="14" fill="#8E9096"/></g>')
    add(I.box(4.8, 2.0, 2.75, 1.6, 1.4, 0.4, "#FFFFFF"))            # dough tray
    add(I.box(4.9, 2.1, 3.15, 0.6, 0.6, 0.35, "#E6C9A1")); add(I.box(5.7, 2.1, 3.15, 0.6, 0.6, 0.35, "#E6C9A1"))
    add(I.box(1.4, 5.4, 0, 1.8, 1.4, 1.6, "#EDE5D8")); add(I.box(1.5, 7.0, 0, 1.8, 1.4, 1.3, "#EDE5D8"))

    # --- oven (steel) with timer and glowing window
    add(I.box(9, 1, 0, 6, 3.4, 6.2, STEEL))
    add(I.faceY(9.8, 14.2, 4.4, 1.2, 4.8, "#4A4A4F"))
    add(f'<g class="glow">{I.faceY(10.2, 13.8, 4.4, 1.6, 4.4, "#F0C38E")}</g>')
    add(I.faceY(10.4, 12.6, 4.4, 5.2, 5.9, "#2F3136"))
    t = P(11.5, 4.4, 5.35)
    add(f'<text x="{t[0]}" y="{t[1]+3}" font-size="11" font-weight="700" fill="#A9BCF3" text-anchor="middle">08<tspan class="blink">:</tspan>12</text>')
    st = P(12, 2.7, 6.4)
    add(f'<g class="steam" fill="#FFFFFF"><rect x="{st[0]-12}" y="{st[1]}" width="10" height="10"/><rect x="{st[0]}" y="{st[1]-4}" width="12" height="12"/><rect x="{st[0]+12}" y="{st[1]}" width="8" height="8"/></g>')
    # bread rack next to oven
    add(I.box(15.6, 1.4, 0, 1.6, 2.8, 5.6, "#D6D8DB"))
    for Z in (1.4, 2.8, 4.2):
        add(I.box(15.7, 1.6, Z, 1.4, 2.4, 0.15, "#B9BCC1"))
        add(I.box(15.8, 2.0, Z + 0.15, 0.55, 0.9, 0.45, "#D9A36A")); add(I.box(16.5, 2.6, Z + 0.15, 0.55, 0.9, 0.45, "#D9A36A"))

    # --- decorating island (oak + marble) with turntable cake
    add(I.box(22, 1.5, 0, 7, 3.4, 2.2, OAK)); add(I.box(22, 1.5, 2.2, 7, 3.4, 0.4, MARBLE, top="#F9F8F6"))
    add(I.box(24.4, 2.2, 2.6, 2.4, 2.0, 0.25, "#B8BBC0"))
    add(I.box(24.6, 2.4, 2.85, 2.0, 1.6, 1.4, "#FFFFFF")); add(I.box(24.9, 2.6, 4.25, 1.4, 1.2, 0.9, "#FFFFFF"))
    for i, (X, Y) in enumerate(((25.0, 2.7), (25.6, 2.7), (26.1, 3.1), (25.0, 3.6), (25.6, 3.7))):
        r = P(X, Y, 5.15)
        add(f'<circle class="ros" style="animation-delay:{i*0.6:.1f}s" cx="{r[0]}" cy="{r[1]}" r="3.4" fill="#FFFFFF" stroke="#D9DEEE"/>')
    tp = P(25.6, 3.2, 5.6)
    add(f'<rect x="{tp[0]-3}" y="{tp[1]-3}" width="6" height="6" fill="#8AA3EC"/>')
    for i, (X, Y) in enumerate(((24.9, 3.9), (25.9, 3.6), (26.3, 3.0))):
        sp = P(X, Y, 5.5)
        add(f'<circle class="spr" style="animation-delay:{i*0.4:.1f}s" cx="{sp[0]}" cy="{sp[1]}" r="2.4" fill="#6683E0"/>')
    add(I.box(27.4, 2.3, 2.6, 1.1, 1.1, 0.9, "#F4F1ED")); add(I.box(22.6, 2.3, 2.6, 1.2, 1.0, 0.5, "#EDE7DF"))

    # --- packing station: box with folding lid + stack appearing
    add(I.box(31, 1.5, 0, 6, 3.4, 2.2, OAK)); add(I.box(31, 1.5, 2.2, 6, 3.4, 0.4, MARBLE, top="#F9F8F6"))
    add(I.box(32.0, 2.3, 2.6, 2.0, 1.8, 1.3, "#FFFFFF"))
    lid = I.poly([P(32.0, 4.1, 3.9), P(34.0, 4.1, 3.9), P(34.0, 4.1, 5.0), P(32.0, 4.1, 5.0)], "#F4F1ED")
    add(f'<g class="lid">{lid}</g>')
    add(I.faceY(32.9, 33.1, 4.1, 2.6, 3.9, "#6683E0"))
    add(I.box(34.6, 2.0, 2.6, 1.8, 1.6, 0.9, "#FFFFFF")); add(f'<g class="stack">{I.box(34.6, 2.0, 3.5, 1.8, 1.6, 0.9, "#FFFFFF")}</g>')
    add(I.box(35.2, 4.4, 0, 1.4, 1.4, 0.8, "#F4F1ED")); add(I.box(35.2, 4.4, 0.8, 1.4, 1.4, 0.8, "#F4F1ED"))

    # --- stock room: an alcove behind the kitchen with a few racks and a fridge
    for RXp in (35.0, 39.4):
        add(I.box(RXp, AL + 0.3, 0, 3.6, 1.4, 5.4, "#D6D8DB"))
        for Z in (0.4, 1.9, 3.4):
            add(I.box(RXp + 0.1, AL + 0.4, Z, 3.4, 1.2, 0.12, "#B9BCC1"))
            add(I.box(RXp + 0.2, AL + 0.5, Z + 0.12, 1.0, 0.9, 0.9, "#EDE5D8")); add(I.box(RXp + 1.4, AL + 0.5, Z + 0.12, 0.9, 0.9, 0.7, "#F4F1ED"))
            add(I.box(RXp + 2.5, AL + 0.5, Z + 0.12, 0.8, 0.9, 1.0, "#E6C9A1"))
    add(I.box(44.0, AL + 0.3, 0, 2.4, 1.4, 5.4, "#D6D8DB"))
    for Z in (0.4, 1.9, 3.4):
        add(I.box(44.1, AL + 0.4, Z, 2.2, 1.2, 0.12, "#B9BCC1")); add(I.box(44.3, AL + 0.5, Z + 0.12, 1.6, 0.9, 0.8, "#DCE3F7"))
    add(I.box(47.2, AL + 0.3, 0, 2.6, 3.6, 6.0, "#E9EBEE", top="#F4F5F7"))
    add(I.faceX(49.8, AL + 0.8, AL + 3.6, 0.4, 5.6, "#DCDFE3")); add(I.faceX(49.8, AL + 1.2, AL + 1.4, 2.4, 3.6, "#8E9096"))
    add(I.box(35.4, AL + 3.4, 0, 3.0, 2.4, 0.3, OAK))
    for (X, Y, Z) in ((35.5, AL + 3.5, 0.3), (36.9, AL + 3.5, 0.3), (35.5, AL + 4.6, 0.3), (36.9, AL + 4.6, 0.3), (36.2, AL + 4.0, 1.2)):
        add(I.box(X, Y, Z, 1.3, 1.0, 0.9, "#EDE5D8"))
    add(I.box(34, 0, 0, 6.0, 0.6, 2.6, WALL)); add(I.box(43.5, 0, 0, RX - 43.5, 0.6, 2.6, WALL))


    # ---------- figures
    def vox(cx, cy, shirt, skin, hair, kind="cust", face="L", cls="bob", arm=None, extra=""):
        s = [f'<g class="{cls}">']
        x, y = P(cx, cy)
        s.append(f'<ellipse cx="{x}" cy="{y}" rx="22" ry="9" fill="#3A3530" opacity="0.08"/>')
        if face == "L":
            s.append(f'<g class="lgA">{I.box(cx - 0.8, cy - 0.35, 0, 0.75, 0.7, 1.0, "#55525A")}</g><g class="lgB">{I.box(cx + 0.05, cy - 0.35, 0, 0.75, 0.7, 1.0, "#55525A")}</g>')
            s.append(I.box(cx - 0.9, cy - 0.6, 1.0, 1.8, 1.2, 1.5, shirt))
            if kind in ("chef", "deco", "pack", "cash"):
                s.append(I.faceY(cx - 0.6, cx + 0.6, cy + 0.6, 1.05, 2.3, "#FFFFFF"))
            if arm:
                s.append(f'<g class="{arm}">{I.box(cx + 0.9, cy - 0.2, 1.4, 0.45, 0.9, 0.9, shirt)}</g>')
            s.append(I.box(cx - 1.05, cy - 1.0, 2.5, 2.1, 2.0, 1.9, skin))
            s.append(I.faceY(cx - 0.6, cx - 0.35, cy + 1.0, 3.25, 3.6, INK))
            s.append(I.faceY(cx + 0.35, cx + 0.6, cy + 1.0, 3.25, 3.6, INK))
        else:
            s.append(f'<g class="lgA">{I.box(cx - 0.35, cy - 0.8, 0, 0.7, 0.75, 1.0, "#55525A")}</g><g class="lgB">{I.box(cx - 0.35, cy + 0.05, 0, 0.7, 0.75, 1.0, "#55525A")}</g>')
            s.append(I.box(cx - 0.6, cy - 0.9, 1.0, 1.2, 1.8, 1.5, shirt))
            s.append(I.box(cx - 1.0, cy - 1.05, 2.5, 2.0, 2.1, 1.9, skin))
            s.append(I.faceX(cx + 1.0, cy - 0.6, cy - 0.35, 3.25, 3.6, INK))
            s.append(I.faceX(cx + 1.0, cy + 0.35, cy + 0.6, 3.25, 3.6, INK))
        if kind == "chef":
            s.append(I.box(cx - 1.05, cy - 1.0, 4.4, 2.1, 2.0, 1.1, "#FFFFFF", top="#FFFFFF"))
        elif kind == "rider":
            s.append(I.box(cx - 1.15, cy - 1.1, 4.2, 2.3, 2.2, 0.7, GREEN_D))
        elif kind in ("deco", "pack"):
            s.append(I.box(cx - 1.1, cy - 1.05, 4.25, 2.2, 2.1, 0.5, "#8AA3EC" if kind == "deco" else "#C9D4F5"))
        elif kind == "cash":
            s.append(I.box(cx - 1.1, cy - 1.05, 4.2, 2.2, 2.1, 0.55, hair)); s.append(I.box(cx - 1.1, cy - 1.05, 3.2, 0.4, 2.1, 1.2, hair))
        else:
            s.append(I.box(cx - 1.1, cy - 1.05, 4.2, 2.2, 2.1, 0.55, hair))
        if kind == "box":
            s.append(I.box(cx - 0.9, cy + 0.6, 1.4, 1.8, 1.0, 1.2, "#FFFFFF"))
            s.append(I.faceY(cx - 0.1, cx + 0.1, cy + 1.6, 1.4, 2.6, "#6683E0"))
        s.append(extra)
        s.append('</g>')
        return "".join(s)

    # chef carrying a tray into the oven
    tray = (f'<g class="tray">{I.box(10.8, 8.6, 2.2, 2.6, 1.2, 0.15, "#B8BBC0")}'
            f'{I.box(11.0, 8.75, 2.35, 0.65, 0.8, 0.45, "#E6C9A1")}{I.box(11.85, 8.75, 2.35, 0.65, 0.8, 0.45, "#E6C9A1")}{I.box(12.7, 8.75, 2.35, 0.55, 0.8, 0.45, "#E6C9A1")}</g>')
    def carry(kind, cx, cy, what="ticket"):
        if what == "ticket":
            return f'<g class="carry-{kind}" opacity="0">{I.faceY(cx + 0.2, cx + 1.0, cy + 1.2, 2.2, 3.2, "#FFFFFF")}{I.faceY(cx + 0.2, cx + 1.0, cy + 1.2, 3.0, 3.2, "#8AA3EC")}</g>'
        if what == "cake":
            return f'<g class="carry-{kind}" opacity="0">{I.box(cx - 0.7, cy + 0.6, 2.2, 1.4, 1.0, 0.9, "#FFFFFF")}{I.box(cx - 0.2, cy + 0.9, 3.1, 0.4, 0.4, 0.3, "#8AA3EC")}</g>'
        return f'<g class="carry-{kind}" opacity="0">{I.box(cx - 0.9, cy + 0.6, 1.6, 1.8, 1.1, 1.2, "#FFFFFF")}{I.faceY(cx - 0.1, cx + 0.1, cy + 1.7, 1.6, 2.8, "#3450B0")}</g>'

    add(f'<g class="mv-chef">{vox(12, 8, "#FFFFFF", "#C9976F", None, "chef", cls="bob2", extra=tray + carry("chef", 12, 8))}</g>')
    # decorator piping
    bag = P(25.2, 6.2, 5.2)
    piping = (f'<g class="pipe"><polygon points="{bag[0]-6},{bag[1]-16} {bag[0]+8},{bag[1]-12} {bag[0]+1},{bag[1]+6}" fill="#FFFFFF" stroke="#C9CCD6"/>'
              f'<rect x="{bag[0]-2}" y="{bag[1]+4}" width="4" height="5" fill="#8E9096"/></g>')
    add(f'<g class="mv-deco">{vox(25.5, 8, "#E8EDFB", "#EBC8A8", None, "deco", cls="bob2", arm="pipe", extra=piping + carry("deco", 25.5, 8, "cake"))}</g>')
    # packer folding boxes
    packer = vox(34.2, 8, "#F1EEEA", "#B07F5C", None, "pack", cls="bob2", arm="tap", extra=carry("pack", 34.2, 8, "box"))
    add(f'<g class="mv-pack">{packer}</g>')

    # extra ticket the cashier pins (journey demo shows it)
    add(f'<g class="tk4" opacity="0">{I.faceX(0, 9.0, 10.5, 4.4, 6.4, "#FFFFFF")}{I.faceX(0, 9.0, 10.5, 6.0, 6.4, "#3450B0")}</g>')

    # cashier behind counter (drawn before counter so the counter hides the legs)
    add(f'<g class="mv-cash">{vox(21.0, 15.2, "#3450B0", "#EBC8A8", "#3A2E29", "cash", cls="bob", arm="tap", extra=carry("cash", 21.0, 15.2))}</g>')

    # --- divider + marble counter
    add(I.box(0, 17, 0, 12, 0.9, 2.4, WALL)); add(I.box(32, 17, 0, RX - 32, 0.9, 2.4, WALL))
    add(I.box(14, 17, 0, 16, 2.6, 2.8, OAK)); add(I.box(13.8, 16.8, 2.8, 16.4, 3.0, 0.45, MARBLE, top="#FBFAF8"))
    # coffee machine at left end with steam
    add(I.box(14.4, 17.2, 3.25, 2.2, 1.6, 2.4, "#D9DBDE")); add(I.faceY(14.8, 16.2, 18.8, 4.0, 5.2, "#3A3C42"))
    add(I.box(15.1, 18.2, 3.25, 0.7, 0.6, 0.6, "#FFFFFF"))
    cs = P(15.5, 18.4, 4.2)
    add(f'<g class="steam" fill="#FFFFFF"><rect x="{cs[0]-4}" y="{cs[1]-6}" width="6" height="6"/><rect x="{cs[0]+2}" y="{cs[1]-10}" width="5" height="5"/><rect x="{cs[0]-2}" y="{cs[1]-8}" width="4" height="4"/></g>')
    # POS terminal facing the customer
    add(I.box(19.6, 17.6, 3.25, 2.4, 1.0, 0.3, "#34343A")); add(I.box(20.1, 17.8, 3.55, 1.4, 0.4, 1.6, "#34343A"))
    add(I.faceY(20.2, 21.4, 18.2, 3.75, 4.95, "#A9BCF3"))
    tt = P(20.8, 18.2, 4.15)
    add(f'<text x="{tt[0]}" y="{tt[1]}" font-size="9" font-weight="700" fill="#1E2B5E" text-anchor="middle">$45</text>')
    # receipt printer + printing paper
    add(I.box(22.5, 17.6, 3.25, 1.3, 1.1, 0.8, "#F1F1F1"))
    rp = I.poly([P(22.8, 18.2, 4.05), P(23.5, 18.2, 4.05), P(23.5, 18.2, 5.6), P(22.8, 18.2, 5.6)], "#FFFFFF", ' stroke="#D5D5D5"')
    add(f'<g class="receipt">{rp}</g>')
    # KHQR stand
    add(I.box(18.0, 18.6, 3.25, 1.2, 0.3, 1.6, "#FFFFFF"))
    q = I.P(18.6, 18.9, 4.05)
    add(f'<g>' + "".join(f'<rect x="{q[0]-7+dx*5}" y="{q[1]-7+dy*5}" width="4" height="4" fill="{INK}"/>' for dx, dy in ((0, 0), (2, 0), (1, 1), (0, 2), (2, 2), (1, 2))) + '</g>')
    # glass display case with cakes
    add(I.box(25.0, 17.3, 3.25, 3.6, 2.0, 1.7, "#E3EAF7", top="#F2F5FB"))
    for X, col in ((25.4, "#FFFFFF"), (26.6, "#E6C9A1"), (27.8, "#F4F1ED")):
        add(I.box(X, 17.8, 3.3, 0.9, 0.9, 0.6, col))
    # paid toast
    nb = P(20.6, 24.4, 6.6)
    pt = (nb[0], nb[1] - 32)
    if not journey: add(f'<g class="paid"><rect x="{pt[0]-72}" y="{pt[1]-58}" width="144" height="34" rx="17" fill="#3450B0"/>'
        f'<path d="M{pt[0]-56} {pt[1]-41} l5 5 l9 -10" fill="none" stroke="#FFFFFF" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<text x="{pt[0]+10}" y="{pt[1]-36}" font-size="14" font-weight="700" fill="#FFFFFF" text-anchor="middle">Paid by KHQR</text></g>')

    # --- pickup shelf + new box sliding in
    add(I.box(33, 18.4, 0, 10, 1.6, 4.4, OAK))
    for bx in (33.6, 36.2):
        add(I.box(bx, 18.7, 4.4, 2.0, 1.2, 1.4, "#FFFFFF")); add(I.faceY(bx + 0.9, bx + 1.1, 19.9, 4.4, 5.8, "#3450B0"))
    add(f'<g class="stack" style="animation-duration:12s">{I.box(38.8, 18.7, 4.4, 2.0, 1.2, 1.4, "#FFFFFF")}{I.faceY(39.7, 39.9, 19.9, 4.4, 5.8, "#3450B0")}</g>')
    for bx in (33.6, 36.2):
        add(I.box(bx, 18.7, 0.6, 2.0, 1.2, 1.4, "#FFFFFF")); add(I.faceY(bx + 0.9, bx + 1.1, 19.9, 0.6, 2.0, "#3450B0"))
    add(f'<g class="shelfbox" opacity="0">{I.box(38.8, 18.7, 0.6, 2.0, 1.2, 1.4, "#FFFFFF")}{I.faceY(39.7, 39.9, 19.9, 0.6, 2.0, "#3450B0")}</g>')
    if journey:
        add(f'<g class="mv-pack2" opacity="0">{packer.replace("carry-pack", "carry-pack2")}</g>')

    # --- bench + waiting customers (one checking phone)
    add(I.box(0.6, 22, 0, 2.2, 13, 1.4, OAK))
    phone = I.faceX(5.7, 26.6, 27.0, 2.4, 3.0, "#A9BCF3")
    for i, Y in enumerate((23.4, 27.0)):
        ex = f'<g class="phone">{I.faceX(5.65, Y - 0.25, Y + 0.25, 2.5, 3.1, "#A9BCF3")}</g>' if i == 1 else ""
        add(vox(4.6, Y, ("#E2DCD5", "#DCE3F7", "#EDE8E2")[i], ("#EBC8A8", "#B07F5C", "#F2D6BE")[i], ("#2F2724", "#5B4334", "#3A2E29")[i], face="R", extra=ex))

    # --- dine-in tables reserved for pre-order pickups, ordered by pickup date
    TABLES = [(39, 23.0, "Today 15:00", "#1052", True), (39, 28.0, "Today 17:30", "#1055", True),
              (39, 33.0, "Tomorrow 10:00", "#1058", False), (39, 38.0, "Sat 20 Dec", "#1061", False)]
    WALNUT, FABRIC, BRASS, STONE = "#6B4F3A", "#D9D2C8", "#C8A96A", "#F4F2EF"

    def octa(cx, cy, r, z, th, top, side):
        import math as _m
        pts = [(cx + r * _m.cos(_m.radians(22.5 + 45 * k)), cy + r * _m.sin(_m.radians(22.5 + 45 * k))) for k in range(8)]
        out = []
        for k in range(8):
            a, b = pts[k], pts[(k + 1) % 8]
            ph = _m.radians(45 * k + 45)
            nx, ny = _m.cos(ph), _m.sin(ph)
            if nx + ny > 0.05:
                col = shade(side, -0.12 * max(nx, 0))
                out.append(I.poly([P(a[0], a[1], z), P(b[0], b[1], z), P(b[0], b[1], z + th), P(a[0], a[1], z + th)], col))
        out.append(I.poly([P(x, y, z + th) for x, y in pts], top))
        return "".join(out)

    def armchair(x0, cy, back_far):
        out = [I.box(x0, cy - 0.85, 0, 1.5, 1.7, 0.35, WALNUT), I.box(x0, cy - 0.85, 0.35, 1.5, 1.7, 0.5, FABRIC)]
        bx = x0 + 1.15 if back_far else x0
        arms = [I.box(x0, cy - 0.95, 0.85, 1.5, 0.3, 0.45, FABRIC), I.box(x0, cy + 0.65, 0.85, 1.5, 0.3, 0.45, FABRIC)]
        backrest = I.box(bx, cy - 0.85, 0.85, 0.35, 1.7, 1.25, shade(FABRIC, -0.04))
        if back_far:
            return "".join(out + [arms[0]] + [arms[1]] + [backrest])
        return "".join([out[0], backrest] + out[1:] + arms)

    for i, (X, Y, when, num, today) in enumerate(TABLES):
        cx, cy = X + 1.6, Y + 1.2
        add(octa(cx, cy, 2.7, 0, 0.04, "#EAE3D9", "#E0D7CB"))
        if today:
            c = P(cx, cy)
            if i == 0 and not journey:   # late pickup: stronger, darker double pulse
                add(f'<ellipse class="alert" cx="{c[0]}" cy="{c[1]}" rx="58" ry="26" fill="#3450B0" fill-opacity="0.08" stroke="{LATE}" stroke-width="3.5"/>'
                    f'<ellipse class="alert" style="animation-delay:.8s" cx="{c[0]}" cy="{c[1]}" rx="58" ry="26" fill="none" stroke="{LATE}" stroke-width="3.5"/>')
            else:
                add(f'<ellipse class="alert" cx="{c[0]}" cy="{c[1]}" rx="56" ry="25" fill="none" stroke="#3450B0" stroke-width="2.5"/>')
        add(armchair(cx - 3.1, cy, False))
        if today:
            seat = vox(cx - 2.2, cy, ("#DCE3F7", "#E2DCD5")[i], ("#C9976F", "#F2D6BE")[i], ("#2F2724", "#6B4E3B")[i], face="R")
            add(f'<g transform="translate(0,7)">{seat}</g>')
        add(octa(cx, cy, 0.8, 0, 0.14, shade(WALNUT, 0.2), WALNUT))
        add(I.box(cx - 0.2, cy - 0.2, 0.14, 0.4, 0.4, 1.76, WALNUT))
        add(octa(cx, cy, 1.75, 1.86, 0.06, BRASS, shade(BRASS, -0.1)))
        add(octa(cx, cy, 1.7, 1.92, 0.16, STONE, "#E2DED8"))
        add(I.box(cx - 0.15, cy - 0.55, 2.08, 0.3, 0.3, 0.55, "#FFFFFF")); add(I.box(cx - 0.1, cy - 0.5, 2.63, 0.2, 0.2, 0.35, "#9DB1A0"))
        add(I.faceY(cx + 0.2, cx + 1.0, cy + 0.55, 2.08, 2.55, BRASS)); add(I.faceY(cx + 0.28, cx + 0.92, cy + 0.56, 2.16, 2.48, "#24398A" if today else "#FFFFFF"))
        add(armchair(cx + 1.6, cy, True))
        lt, lb = P(cx, cy, 10.5), P(cx, cy, 6.3)
        add(f'<line x1="{lt[0]}" y1="{lt[1]}" x2="{lb[0]}" y2="{lb[1]}" stroke="#B9A58E" stroke-width="1"/>')
        add(octa(cx, cy, 0.55, 5.7, 0.6, shade(BRASS, 0.25), BRASS))
    tl = P(44.0, 41.5)
    add(f'<text x="{tl[0]}" y="{tl[1]+16}" font-size="12" font-weight="600" fill="#7F7770">Pre-order tables, by pickup date</text>')
    def table_pills():
        for i, (X, Y, when, num, today) in enumerate(TABLES):
            late = i == 0 and not journey
            if late:
                when = "Late 3 min, 15:00"
            tx, ty = P(X + 1.6, Y + 1.2, 2.9)
            w = 30 + len(when) * 7.6 + 46
            x, y = tx + 44 + w / 2, ty + 12
            bg, fg, sub = ("#24398A", "#FFFFFF", "#C9D4F5") if today else ("#FFFFFF", INK, "#7F7770")
            if late:
                bg = LATE
            if not journey:
                add('<g data-tap="1" style="cursor: pointer" onClick="{{open' + num[1:] + '}}">')
            bell = (f'<path d="M{x - w/2 + 14} {y - 22} a6 6 0 0 1 12 0 v5 l2 3 h-16 l2 -3 z" fill="none" stroke="{fg}" stroke-width="1.6"/>'
                    f'<circle class="alert-dot" cx="{x - w/2 + 26}" cy="{y - 30}" r="3.5" fill="#F2B8CB"/>') if today else \
                   f'<rect x="{x - w/2 + 13}" y="{y - 30}" width="14" height="13" rx="2" fill="none" stroke="{fg}" stroke-width="1.5"/><line x1="{x - w/2 + 13}" y1="{y - 26}" x2="{x - w/2 + 27}" y2="{y - 26}" stroke="{fg}" stroke-width="1.5"/>'
            add(f'<line x1="{tx + 6}" y1="{ty}" x2="{x - w/2}" y2="{y - 25}" stroke="{"#24398A" if today else "#B9C0D6"}" stroke-width="1.5"/><circle cx="{tx + 6}" cy="{ty}" r="2.5" fill="{"#24398A" if today else "#B9C0D6"}"/>')
            add(f'<g><rect x="{x - w/2}" y="{y - 40}" width="{w}" height="30" rx="15" fill="{bg}" stroke="#D9DEEE"/>{bell}'
                f'<text x="{x - w/2 + 34}" y="{y - 20}" font-size="12.5" font-weight="700" fill="{fg}">{when}</text>'
                f'<text x="{x + w/2 - 10}" y="{y - 20}" font-size="11.5" font-weight="600" fill="{sub}" text-anchor="end">{num}</text></g>')
            if not journey:
                add('</g>')
        sr = P(42.0, AL + 2.0, 7.2)
        add(f'<g><rect x="{sr[0]-86}" y="{sr[1]-30}" width="172" height="28" rx="14" fill="#FFFFFF" stroke="#E4DFD9"/>'
            f'<text x="{sr[0]-74}" y="{sr[1]-11}" font-size="12.5" font-weight="700" fill="{INK}">Stock room</text>'
            f'<rect x="{sr[0]+4}" y="{sr[1]-25}" width="76" height="18" rx="9" fill="#E9EEFB"/><text x="{sr[0]+42}" y="{sr[1]-12}" font-size="11" font-weight="700" fill="#24398A" text-anchor="middle">2 items low</text></g>')

    # --- plant by the entrance
    add(I.box(17.5, 38.5, 0, 1.6, 1.6, 1.4, "#E3DCD3"))
    add(f'<g class="leaf">{I.box(17.6, 38.6, 1.4, 1.4, 1.4, 1.2, "#9DB1A0")}{I.box(17.9, 38.9, 2.6, 0.9, 0.9, 0.9, "#AFC1B1")}</g>')
    # delivery rider waits to the right of the entrance with an insulated bag
    rbag = I.box(29.0, 39.2, 1.2, 0.8, 1.4, 1.6, GREEN_D)
    add(f'<g class="mv-rider">{vox(30.5, 39.5, GREEN, "#B07F5C", None, "rider", cls="bob", extra=rbag + carry("rider", 30.5, 39.5, "box"))}</g>')
    ds = P(30.5, 41.6)
    add(f'<text x="{ds[0]+6}" y="{ds[1]+22}" font-size="12" font-weight="600" fill="#2F7D52" text-anchor="middle">Delivery pickup</text>')

    if journey:
        table_pills()
        add('</svg>')
        return "".join(o)
    # --- moving customers
    add(f'<g class="walk">{vox(22, 22.8, "#A9BCF3", "#C9976F", "#2F2724", cls="bob2")}</g>')
    add(f'<g class="leave">{vox(35, 23.6, "#E2DCD5", "#F2D6BE", "#6B4E3B", "box", cls="bob2")}</g>')

    # --- badges
    for (X, Y, Z, k, lab, sw) in [(0.2, 6.5, 8.6, "confirmed", None, False), (12, 8, 7.4, "baking", None, True),
                                   (25.5, 8, 7.2, "decorating", None, False), (30.5, 39.5, 6.8, "delivery", "Out", False),
                                   (20.6, 24.4, 6.6, "new", "New order", False), (38, 19, 7.6, "ready", None, True),
                                   (22.0, 43.5, 1.2, "done", None, True)]:
        x, y = P(X, Y, Z)
        add(badge_svg(x, y, k, lab, sw, line="#E4DFD9"))
        if k == "decorating":   # where work piles up: queue size + bottleneck tag beside the badge
            bx0, by0 = x + 78, y - 50
            add(f'<g class="pop" style="animation-duration:3s"><rect x="{bx0}" y="{by0}" width="178" height="36" rx="18" fill="{LATE}"/>'
                f'<text x="{bx0 + 16}" y="{by0 + 23}" font-size="13.5" font-weight="700" fill="#FFFFFF">4 waiting, bottleneck</text></g>')
    # small action labels
    for (X, Y, Z, txt) in [(21, 15.2, 5.6, "Billing"), (34.2, 8, 6.4, "Packing")]:
        x, y = P(X, Y, Z)
        add(f'<g><rect x="{x-34}" y="{y-26}" width="68" height="22" rx="11" fill="#FFFFFF" stroke="#E4DFD9"/><text x="{x}" y="{y-11}" font-size="12" font-weight="600" fill="{INK}" text-anchor="middle">{txt}</text></g>')
    table_pills()
    e = P(26, RY)
    add(f'<text x="{e[0]}" y="{e[1]+30}" font-size="13" fill="#7F7770" text-anchor="middle">Entrance</text>')
    add('</svg>')
    return "".join(o)


ZOOM_SCRIPT = """<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":1600,"height":1000}}'>
class Component extends DCLogic {
constructor(props) {
super(props);
this.state = { z: 1, px: 0, py: 0 };
this.drag = null;
}
fit(z, px, py) {
const W = 1122, H = 866;
z = Math.min(3, Math.max(1, z));
px = Math.min(0, Math.max(W - W * z, px));
py = Math.min(0, Math.max(H - H * z, py));
return { z: Math.round(z * 100) / 100, px: Math.round(px), py: Math.round(py) };
}
zoomAt(f, mx, my) {
const s = this.state;
const z = Math.min(3, Math.max(1, s.z * f));
const k = z / s.z;
this.setState(this.fit(z, mx - (mx - s.px) * k, my - (my - s.py) * k));
}
renderVals() {
const s = this.state;
return {
z: s.z, px: s.px, py: s.py, zoomPct: Math.round(s.z * 100) + '%',
zoomIn: () => this.zoomAt(1.25, 561, 433),
zoomOut: () => this.zoomAt(0.8, 561, 433),
reset: () => this.setState({ z: 1, px: 0, py: 0 }),
onWheel: (e) => { const r = e.currentTarget.getBoundingClientRect(); const k = r.width / 1122; this.zoomAt(e.deltaY < 0 ? 1.12 : 1 / 1.12, (e.clientX - r.left) / k, (e.clientY - r.top) / k); },
onDown: (e) => { if (e.target && e.target.closest && e.target.closest('button')) return; const r = e.currentTarget.getBoundingClientRect(); this.drag = { x: e.clientX, y: e.clientY, px: this.state.px, py: this.state.py, k: r.width / 1122 }; },
onMove: (e) => { const d = this.drag; if (!d) return; this.setState(this.fit(this.state.z, d.px + (e.clientX - d.x) / d.k, d.py + (e.clientY - d.y) / d.k)); },
onUp: () => { this.drag = null; }
};
}
}
</script>"""


def main_script():
    """Zoom and pan, plus tap-for-details and the offline preview on the sync pill."""
    data = {k: {"t": v[0], "s": v[1], "bg": v[2], "fg": INK if v[2] == "#C9D4F5" else "#FFFFFF", "who": v[3], "l": v[4:]} for k, v in ORDERS.items()}
    opens = "\n".join(f"open{k}: () => this.setState({{ sel: '{k}' }})," for k in ORDERS)
    s = ZOOM_SCRIPT.replace("this.state = { z: 1, px: 0, py: 0 };", "this.state = { z: 1, px: 0, py: 0, sel: null, off: false };\nthis.orders = " + json.dumps(data) + ";")
    s = s.replace("e.target.closest('button')", "e.target.closest('button, [data-tap]')")
    s = s.replace("const s = this.state;\nreturn {", "const s = this.state;\nconst o = s.sel ? this.orders[s.sel] : null;\nreturn {\n"
                  "cardShow: o ? 'flex' : 'none', cardTitle: o ? o.t : '', cardStatus: o ? o.s : '', cardBg: o ? o.bg : '#24398A', cardFg: o ? o.fg : '#FFFFFF', cardWho: o ? o.who : '',\n"
                  "cardL1: o ? o.l[0] : '', cardL2: o ? o.l[1] : '', cardL3: o ? o.l[2] : '', cardL4: o ? o.l[3] : '',\n"
                  "closeCard: () => this.setState({ sel: null }),\n" + opens + "\n"
                  "toggleSync: () => this.setState({ off: !s.off }),\n"
                  "syncText: s.off ? 'Offline, 3 sales saved here' : 'Synced 15:02 with Google Sheet',\n"
                  "syncBg: s.off ? '#24398A' : '#FFFFFF', syncFg: s.off ? '#FFFFFF' : '#2E2A33', syncDot: s.off ? '#F2B8CB' : '#3450B0', syncLine: s.off ? '#24398A' : '#E4DFD9',\n"
                  "syncHint: s.off ? 'Preview: tap to reconnect' : 'Tap to preview offline',", 1)
    assert "this.orders" in s and "cardShow" in s and "button, [data-tap]" in s
    return s


def detail_card():
    """Order detail card, shown over the map when an order is tapped."""
    return ('<div data-tap="1" style="position: absolute; left: 16px; top: 16px; width: 330px; box-sizing: border-box; padding: 18px 20px; border-radius: 16px; background: #FFFFFF; border: 1px solid #E4DFD9; '
            'box-shadow: 0 18px 40px rgba(46,42,51,.14); display: {{cardShow}}; flex-direction: column; gap: 8px; cursor: default">'
            '<div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 10px">'
            '<span style="font-size: 18px; font-weight: 700; color: #2E2A33; line-height: 1.25">{{cardTitle}}</span>'
            '<button type="button" aria-label="Close details" onClick="{{closeCard}}" style="flex: none; width: 30px; height: 30px; border-radius: 15px; border: 1px solid #E4DFD9; background: #FFFFFF; color: #2E2A33; font-size: 16px; cursor: pointer">&#215;</button></div>'
            '<div style="display: flex; align-items: center; gap: 8px"><span style="font-size: 12px; font-weight: 700; padding: 4px 10px; border-radius: 999px; background: {{cardBg}}; color: {{cardFg}}">{{cardStatus}}</span>'
            '<span style="font-size: 13px; color: #7F7770">{{cardWho}}</span></div>'
            '<span style="font-size: 14px; color: #2E2A33">{{cardL1}}</span><span style="font-size: 14px; color: #2E2A33">{{cardL2}}</span>'
            '<span style="font-size: 14px; color: #2E2A33">{{cardL3}}</span><span style="font-size: 14px; font-weight: 600; color: #3450B0">{{cardL4}}</span></div>')


def sync_pill():
    return ('<button type="button" onClick="{{toggleSync}}" title="{{syncHint}}" style="display: inline-flex; align-items: center; gap: 8px; padding: 6px 14px; border-radius: 999px; '
            'background: {{syncBg}}; color: {{syncFg}}; border: 1px solid {{syncLine}}; font-family: inherit; font-size: 13px; font-weight: 600; cursor: pointer">'
            '<span style="width: 8px; height: 8px; border-radius: 4px; background: {{syncDot}}"></span>{{syncText}}</button>')


def main_panel():
    """Side panel: tappable orders, pre-order pickups (with the late one), station load, kitchen TV preview."""
    rows = []
    for k, num, item, meta in [("new", "#1048", "2-tier birthday cake", "just now"), ("baking", "#1044", "Kampot pepper caramel", "18 min in oven"),
                               ("decorating", "#1042", "Rose wedding cake", "icing, 25 min"), ("ready", "#1038", "Mondulkiri honey tart", "waiting 6 min")]:
        col, fg = IND[k]
        rows.append('<div data-tap="1" onClick="{{open' + num[1:] + '}}" style="display: flex; gap: 12px; align-items: center; padding: 10px 14px; border-radius: 10px; background: #FAF8F5; border: 1px solid #E4DFD9; cursor: pointer">'
                    f'<span style="width: 4px; align-self: stretch; border-radius: 2px; background: {col}"></span>'
                    f'<div style="flex: 1; display: flex; flex-direction: column; gap: 2px"><span style="font-size: 14px; font-weight: 700; color: {INK}">{num} <span style="font-weight: 500">{item}</span></span>'
                    f'<span style="font-size: 12px; color: #7F7770">{meta}</span></div>'
                    f'<span style="font-size: 11px; font-weight: 700; padding: 3px 9px; border-radius: 999px; background: {col}; color: {fg}">{NAMES[k]}</span></div>')
    pick = ('<div style="padding: 12px 14px; border-radius: 12px; background: #E9EEFB; border: 1px solid #C9D4F5; display: flex; flex-direction: column; gap: 6px">'
            '<div style="display: flex; justify-content: space-between; align-items: center"><span style="font-size: 14px; font-weight: 700; color: #24398A">Pre-order pickups today</span>'
            '<span style="font-size: 12px; font-weight: 700; padding: 3px 9px; border-radius: 999px; background: #24398A; color: #FFFFFF">2</span></div>'
            f'<div data-tap="1" onClick="{{{{open1052}}}}" style="display: flex; justify-content: space-between; align-items: center; gap: 8px; cursor: pointer"><span style="font-size: 13px; color: {INK}">15:00, #1052 Wedding cake, table 1</span>'
            f'<span style="flex: none; font-size: 11px; font-weight: 700; padding: 3px 9px; border-radius: 999px; background: {LATE}; color: #FFFFFF">Late 3 min</span></div>'
            f'<div data-tap="1" onClick="{{{{open1055}}}}" style="font-size: 13px; color: {INK}; cursor: pointer">17:30, #1055 Birthday cake, table 2</div></div>')

    def bar(name, val, pct, col, tag=""):
        return (f'<div style="display: flex; flex-direction: column; gap: 5px"><div style="display: flex; justify-content: space-between; align-items: center; gap: 8px">'
                f'<span style="font-size: 13px; font-weight: 600; color: {INK}">{name}</span><span style="display: flex; align-items: center; gap: 6px; font-size: 12px; color: #7F7770">{val}{tag}</span></div>'
                f'<div style="height: 8px; border-radius: 4px; background: #EEEBE7"><div style="width: {pct}%; height: 8px; border-radius: 4px; background: {col}"></div></div></div>')
    load = ('<div style="padding: 12px 14px; border-radius: 12px; background: #FFFFFF; border: 1px solid #E4DFD9; display: flex; flex-direction: column; gap: 9px">'
            f'<span style="font-size: 14px; font-weight: 700; color: {INK}">Station load</span>'
            + bar("Oven", "3 of 4 slots", 75, "#6683E0")
            + bar("Decorating", "4 waiting", 100, LATE, f'<span style="font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 999px; background: {LATE}; color: #FFFFFF">Bottleneck</span>')
            + bar("Packing", "1 waiting", 25, "#A9BCF3") + '</div>')

    def tv(ini, num, when):
        return (f'<div style="display: flex; align-items: center; gap: 10px; font-size: 13px; color: {INK}"><span style="display: inline-flex; align-items: center; justify-content: center; width: 30px; height: 30px; border-radius: 15px; background: #E9EEFB; color: #24398A; font-size: 11px; font-weight: 700">{ini}</span>'
                f'<span style="flex: 1; font-weight: 700">{num}</span><span style="color: #7F7770">{when}</span></div>')
    screen = ('<div style="padding: 10px; border-radius: 12px; background: #2E2A33; display: flex; flex-direction: column; gap: 6px">'
              '<div style="display: flex; justify-content: space-between; align-items: center; padding: 0 4px"><span style="font-size: 12px; font-weight: 700; color: #FFFFFF">Kitchen TV preview</span><span style="font-size: 11px; color: #C9D4F5">Initials only</span></div>'
              '<div style="padding: 10px 12px; border-radius: 8px; background: #FFFFFF; display: flex; flex-direction: column; gap: 7px">'
              + tv("S.K.", "#1052", "15:00") + tv("D.P.", "#1055", "17:30") + tv("S.O.", "#1038", "now") + '</div></div>')
    return ('<aside style="width: 400px; flex: none; box-sizing: border-box; padding: 22px 20px; border-radius: 18px; background: #FFFFFF; border: 1px solid #E4DFD9; display: flex; flex-direction: column; gap: 10px">'
            f'<div style="display: flex; justify-content: space-between; align-items: baseline"><h2 style="margin: 0; font-size: 22px; font-weight: 600; color: {INK}">Orders</h2><span style="font-size: 13px; color: #7F7770">16 active, tap for details</span></div>'
            + "".join(rows) + pick + load + screen + '</aside>')


def zoom_wrap(svg, line="#E4DFD9", bg="#FBF9F6", overlay=""):
    btn = 'style="width: 36px; height: 36px; border-radius: 18px; border: 1px solid #E4DFD9; background: #FFFFFF; color: #2E2A33; font-size: 18px; font-weight: 600; cursor: pointer"'
    return (f'<div style="flex: 1; border-radius: 18px; background: {bg}; border: 1px solid {line}; overflow: hidden; position: relative; touch-action: none; cursor: grab" '
            'onWheel="{{onWheel}}" onPointerDown="{{onDown}}" onPointerMove="{{onMove}}" onPointerUp="{{onUp}}" onPointerLeave="{{onUp}}">'
            '<div style="width: 1122px; height: 866px; transform-origin: 0 0; transform: translate({{px}}px, {{py}}px) scale({{z}})">'
            f'{svg}</div>'
            '<span style="position: absolute; left: 16px; bottom: 16px; font-size: 12px; color: #7F7770; padding: 6px 10px; border-radius: 999px; background: #FFFFFF; border: 1px solid #E4DFD9">Scroll to zoom, drag to move</span>'
            '<div style="position: absolute; right: 16px; bottom: 16px; display: flex; align-items: center; gap: 6px; padding: 4px; border-radius: 999px; background: #FFFFFF; border: 1px solid #E4DFD9">'
            f'<button type="button" aria-label="Zoom out" onClick="{{{{zoomOut}}}}" {btn}>&#8722;</button>'
            '<span style="min-width: 48px; text-align: center; font-size: 13px; font-weight: 600; color: #2E2A33">{{zoomPct}}</span>'
            f'<button type="button" aria-label="Zoom in" onClick="{{{{zoomIn}}}}" {btn}>+</button>'
            '<button type="button" onClick="{{reset}}" style="height: 36px; padding: 0 14px; border-radius: 18px; border: 1px solid #E4DFD9; background: #FFFFFF; color: #2E2A33; font-size: 13px; font-weight: 600; cursor: pointer">Fit</button>'
            '</div>' + overlay + '</div>')


def pickups_panel(html):
    card = ('<div style="padding: 12px 14px; border-radius: 12px; background: #E9EEFB; border: 1px solid #C9D4F5; display: flex; flex-direction: column; gap: 6px">'
            '<div style="display: flex; justify-content: space-between; align-items: center"><span style="font-size: 14px; font-weight: 700; color: #24398A">Pre-order pickups today</span>'
            '<span style="font-size: 12px; font-weight: 700; padding: 3px 9px; border-radius: 999px; background: #24398A; color: #FFFFFF">2</span></div>'
            '<span style="font-size: 13px; color: #2E2A33">15:00, #1052 Wedding cake, table 1</span>'
            '<span style="font-size: 13px; color: #2E2A33">17:30, #1055 Birthday cake, table 2</span></div>')
    i = html.index('<div style="margin-top: 8px; display: flex; flex-direction: column; gap: 8px"><span style="font-size: 14px; font-weight: 700; color: #2E2A33">Order progress')
    j = html.rindex('</aside>')
    return html[:i] + card + html[j:]


def page():
    bg, card_bg, row_bg, line, ink, muted = "#F4F1ED", "#FFFFFF", "#FAF8F5", "#E4DFD9", "#2E2A33", "#7F7770"
    font = "DM Sans, sans-serif"
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Live kitchen, refined voxel</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap">
<style>
body{{margin:0}}
{CSS_MAIN.replace(chr(10), "")}
</style>
</helmet>
<div style="width: 1600px; height: 1000px; box-sizing: border-box; padding: 28px; background: {bg}; font-family: {font}; color: {ink}; display: flex; flex-direction: column; gap: 22px">
<header style="display: flex; align-items: center; justify-content: space-between; gap: 24px">
<div style="display: flex; align-items: baseline; gap: 16px">
<h1 style="margin: 0; font-size: 34px; font-weight: 600; letter-spacing: -0.01em; color: {ink}">Live kitchen</h1>
<span style="display: inline-flex; align-items: center; gap: 6px; font-size: 14px; font-weight: 600; color: #3450B0"><span class="livedot" style="width: 8px; height: 8px; border-radius: 4px; background: #3450B0"></span>Live</span>
<span style="font-size: 14px; color: {muted}">15:03</span>
{sync_pill()}
</div>
<div style="display: flex; gap: 8px; flex-wrap: wrap; justify-content: flex-end">{chips(font, card_bg, line, ink)}</div>
</header>
<div style="flex: 1; display: flex; gap: 22px; min-height: 0">
{zoom_wrap(scene(), line, overlay=detail_card())}
{main_panel()}
</div>
</div>
</x-dc>
{main_script()}
</body>
</html>
'''


if __name__ == "__main__":
    ROOT = sys.argv[1]
    PROJ = os.path.join(ROOT, "project")
    os.makedirs(PROJ, exist_ok=True)
    html = page()
    with open(os.path.join(PROJ, "Main.dc.html"), "w", encoding="utf-8") as f:
        f.write(html)
    canvas = {"v": 3, "createdOnFiles": {"v": 1, "at": "2026-12-14T06:20:00Z"}, "title": "Bakery live kitchen: refined voxel, full action",
              "launch": {"view": "canvas"}, "pages": [],
              "boards": {"Main.dc.html": {"x": 0, "y": 0, "w": 1600, "h": 1000, "title": "Live kitchen, refined voxel", "is_interactive": True}},
              "order": ["Main.dc.html"], "notes": {}, "designSystems": []}
    with open(os.path.join(PROJ, "canvas.json"), "w", encoding="utf-8") as f:
        json.dump(canvas, f)
    print("Main.dc.html", len(html))
