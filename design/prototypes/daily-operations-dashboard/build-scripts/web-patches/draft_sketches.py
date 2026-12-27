import sys, re
sys.path.insert(0, '/home/claude/proj/bakery-live-kitchen/build-scripts')
from make_directions import Iso, shade
INK, MUTE, LINE = "#2E2A33", "#7F7770", "#E4DFD9"
OAK, WALL, STEEL, GREEN, GREEN_D = "#C9A47C", "#E7E2DC", "#C3C5C8", "#3E9E6A", "#2F7D52"
FONT = "DM Sans, Helvetica, Arial, sans-serif"

def wrap(w, h, body, title, note):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT}">'
            f'<rect width="{w}" height="{h}" fill="#FBF9F6"/>{body}'
            f'<text x="28" y="40" font-size="22" font-weight="700" fill="{INK}">{title}</text>'
            f'<text x="28" y="64" font-size="13" fill="{MUTE}">{note}</text>'
            f'<text x="{w-28}" y="{h-20}" font-size="11" fill="{MUTE}" text-anchor="end">Draft sketch, not built into the board</text></svg>')

def pill(x, y, text, col="#FFFFFF", fg=INK, w=None, dot=None):
    w = w or (len(text) * 7.6 + 28 + (14 if dot else 0))
    s = f'<rect x="{x}" y="{y}" width="{w}" height="30" rx="15" fill="{col}" stroke="#D9DEEE"/>'
    tx = x + 14
    if dot:
        s += f'<circle cx="{x+20}" cy="{y+15}" r="4" fill="{dot}"/>'; tx += 14
    return s + f'<text x="{tx}" y="{y+20}" font-size="12.5" font-weight="700" fill="{fg}">{text}</text>'

def person(I, cx, cy, shirt, skin, hair, cap=None, sc=1.0):
    P = I.P; x, y = P(cx, cy)
    s = f'<ellipse cx="{x}" cy="{y}" rx="16" ry="6" fill="#3A3530" opacity="0.1"/>'
    s += I.box(cx-0.8, cy-0.35, 0, 0.7, 0.7, 1.0, "#55525A") + I.box(cx+0.05, cy-0.35, 0, 0.7, 0.7, 1.0, "#55525A")
    s += I.box(cx-0.9, cy-0.6, 1.0, 1.8, 1.2, 1.5, shirt) + I.box(cx-1.0, cy-1.0, 2.5, 2.0, 2.0, 1.8, skin)
    s += I.faceY(cx-0.6, cx-0.35, cy+1.0, 3.2, 3.5, INK) + I.faceY(cx+0.35, cx+0.6, cy+1.0, 3.2, 3.5, INK)
    s += I.box(cx-1.1, cy-1.05, 4.2, 2.2, 2.1, 0.55, cap or hair)
    if sc != 1.0:
        s = f'<g transform="translate({x} {y}) scale({sc}) translate({-x} {-y})">{s}</g>'
    return s

def floor(I, x0, y0, dx, dy, col="#E3CDAE"):
    return I.box(x0, y0, -0.5, dx, dy, 0.5, col, top=shade(col, 0.1))

# ---------------------------------------------------------------- 1 roller door
def roller(ox=450,oy=150,s=40):
    I = Iso(ox, oy, s); o = []
    o.append(floor(I, -1, -1, 15, 11))
    o.append(I.faceY(2.6, 9.4, 0.15, 0, 7.2, "#DCE6F2"))              # outside seen through the opening
    o.append(I.box(2.6, 0.05, 0, 6.8, 0.5, 0.15, "#BDB6AD"))           # threshold
    o.append(I.box(0, 0, 0, 2.6, 0.6, 8.2, WALL)); o.append(I.box(9.4, 0, 0, 5.6, 0.6, 8.2, WALL))
    o.append(I.box(2.6, 0, 7.2, 6.8, 0.6, 1.0, WALL))                  # lintel
    # door slats, half raised: closed from the top down to z=3.4
    z = 7.2
    while z > 3.4:
        o.append(I.box(2.7, 0.35, z - 0.45, 6.6, 0.18, 0.45, "#D5D8DC", top="#E6E8EB")); z -= 0.45
    o.append(I.box(2.7, 0.3, 3.2, 6.6, 0.25, 0.3, "#8E9096"))          # bottom bar
    o.append(I.box(5.3, 0.2, 3.35, 1.4, 0.2, 0.35, "#55525A"))         # handle
    o.append(I.box(2.4, 0.2, 7.2, 7.2, 0.5, 0.8, "#A9ACB2"))           # roller housing
    o.append(I.box(2.3, 0.0, 0, 0.3, 0.7, 7.2, "#B0B3B8")); o.append(I.box(9.4, 0.0, 0, 0.3, 0.7, 7.2, "#B0B3B8"))  # guide rails
    for (x, y, zz, c) in [(1.0, 3.5, 0, "#E6C9A1"), (2.3, 3.5, 0, "#E6C9A1"), (1.6, 3.7, 1.3, "#EDE5D8"), (11.5, 3.2, 0, "#EDE5D8"), (12.8, 3.2, 0, "#E6C9A1")]:
        o.append(I.box(x, y, zz, 1.3, 1.1, 1.3, c))
    P = I.P; hx, hy = P(6, 0, 8.6); fx, fy = P(7, 9)
    o.append(pill(hx - 95, hy - 44, "Roller door, back wall", dot=GREEN, w=190))
    o.append(pill(fx - 115, fy + 16, "Half open while stock arrives", w=230))
    return wrap(900, 560, "".join(o), "Roller door at the back of the stock room",
                "Slatted steel door in the back wall. Open for supplier deliveries, closed otherwise.")

# ---------------------------------------------------------------- 2 supplier truck
def truck(ox=450,oy=150,s=36):
    I = Iso(ox, oy, s); o = []
    o.append(floor(I, -1, -1, 17, 13, "#D9D6D2"))                          # asphalt yard
    WX = 15.0                                                                # wall plane on the right
    o.append(I.box(WX, 0, 0, 0.6, 2.5, 8.5, WALL)); o.append(I.box(WX, 9.0, 0, 0.6, 3.0, 8.5, WALL))
    o.append(I.box(WX, 2.5, 6.8, 0.6, 6.5, 1.7, WALL))                       # lintel
    o.append(I.faceX(WX + 0.15, 2.5, 9.0, 0, 6.8, "#DCE6F2"))               # opening
    z = 6.8
    while z > 3.4:
        o.append(I.box(WX + 0.2, 2.6, z - 0.45, 0.18, 6.3, 0.45, "#D5D8DC", top="#E6E8EB")); z -= 0.45
    o.append(I.box(WX + 0.15, 2.55, 3.15, 0.3, 6.4, 0.3, "#8E9096"))
    # far wheels, body, cab, near wheels (back to front)
    bx, by = 3.0, 4.0
    for wx in (bx + 1.0, bx + 8.0):
        o.append(I.box(wx, by - 0.5, 0, 1.4, 0.6, 1.4, "#2E2A33"))
    o.append(I.box(bx + 2.6, by, 0.9, 8.4, 3.6, 4.8, "#FFFFFF", top="#F4F1ED"))   # cargo box
    o.append(I.faceY(bx + 3.0, bx + 10.6, by + 3.6, 2.4, 2.9, "#3450B0"))      # blue stripe
    o.append(I.box(bx, by + 0.1, 0.9, 2.6, 3.4, 3.2, "#6683E0"))               # cab
    o.append(I.faceY(bx + 0.3, bx + 2.1, by + 3.5, 2.3, 3.7, "#DCE6F2"))       # side window
    for wx in (bx + 1.0, bx + 8.0):
        o.append(I.box(wx, by + 3.6, 0, 1.4, 0.6, 1.4, "#2E2A33"))
    for i, c in enumerate(("#E6C9A1", "#EDE5D8")):
        o.append(I.box(12.2 + i * 1.3, 9.6, 0, 1.1, 1.0, 1.0, c))
    o.append(I.box(12.5, 9.8, 1.0, 1.0, 0.9, 0.9, "#E6C9A1"))
    o.append(person(I, 11.0, 10.8, GREEN, "#B07F5C", "#2F2724", cap=GREEN_D, sc=0.6))
    P = I.P; tx, ty = P(8, 4, 6.5); cx, cy = P(12.5, 10.5)
    o.append(pill(tx - 95, ty - 48, "Supplier arriving 10:40", col="#141B45", fg="#FFFFFF", dot="#F2B8CB", w=200))
    o.append(pill(cx - 60, cy + 18, "Flour, butter, boxes", w=165))
    return wrap(900, 560, "".join(o), "Supplier truck outside the stock room",
                "Backs up to the roller door when a supplier delivery is due. Driver unloads crates through the opening.")

# ---------------------------------------------------------------- 3 delivery bike
def bike(ox=450,oy=150,s=36):
    I = Iso(ox, oy, s); o = []
    o.append(floor(I, -1, -1, 16, 11, "#E3CDAE"))
    o.append(I.box(-1, -1, -0.5, 16, 0.3, 0.9, "#D8C3A3"))
    o.append(I.box(0, 0, 0, 4.5, 0.6, 7, WALL)); o.append(I.box(10.5, 0, 0, 4.5, 0.6, 7, WALL)); o.append(I.box(4.5, 0, 5.2, 6, 0.6, 1.8, WALL))
    o.append(I.faceY(4.5, 10.5, 0.15, 0, 5.2, "#EFE9E1"))
    o.append(I.box(4.5, 0, 0, 0.35, 0.8, 5.2, "#8E9096")); o.append(I.box(10.15, 0, 0, 0.35, 0.8, 5.2, "#8E9096"))
    bx, by = 4.2, 4.4
    o.append(I.box(bx, by, 0, 1.7, 0.7, 1.7, "#2E2A33")); o.append(I.box(bx + 4.6, by, 0, 1.7, 0.7, 1.7, "#2E2A33"))   # wheels
    o.append(I.box(bx + 0.4, by - 0.1, 1.5, 5.4, 1.0, 0.6, GREEN))                                                      # frame
    o.append(I.box(bx + 4.2, by, 2.1, 1.6, 0.8, 1.7, GREEN))                                                            # front shield
    o.append(I.box(bx + 4.5, by - 0.4, 3.8, 0.5, 1.6, 0.4, "#55525A"))                                                  # handlebar
    o.append(I.box(bx + 1.6, by, 2.1, 2.2, 0.8, 0.5, "#55525A"))                                                        # seat
    o.append(I.box(bx - 1.0, by - 0.5, 2.1, 2.4, 1.8, 2.3, "#FFFFFF"))                                                  # delivery box
    o.append(I.faceY(bx - 0.6, bx + 1.2, by + 1.3, 3.3, 3.5, GREEN)); o.append(I.faceY(bx + 0.1, bx + 0.5, by + 1.3, 2.1, 4.4, GREEN))
    o.append(person(I, bx + 3.2, by + 3.6, GREEN, "#B07F5C", "#2F2724", cap=GREEN_D, sc=0.6))
    P = I.P; x, y = P(7.5, 0)
    o.append(f'<text x="{x}" y="{y-150}" font-size="14" fill="{MUTE}" text-anchor="middle">Entrance</text>')
    o.append(pill(28, 92, "Delivery pickup #1042", col=GREEN, fg="#FFFFFF", w=180))
    o.append(pill(28, 128, "Rider waiting 4 min", w=150))
    return wrap(900, 560, "".join(o), "Delivery bike outside the entrance",
                "Parks by the door while the rider collects a boxed order. Hidden again once the order is picked up.")

# ---------------------------------------------------------------- 4 pre-order board
def board():
    o = []
    o.append(f'<rect x="28" y="92" width="560" height="400" rx="18" fill="#FFFFFF" stroke="{LINE}"/>')
    o.append(f'<text x="52" y="128" font-size="18" font-weight="700" fill="{INK}">Pre-order board</text>')
    o.append(f'<text x="560" y="128" font-size="12" fill="{MUTE}" text-anchor="end">4 pre-orders, by pickup date</text>')
    cols = [("Today", "at tables", "#E9EEFB", [("1052", "Wedding cake", "15:00", "S.K.", True, "Table 1"), ("1055", "Birthday cake", "17:30", "D.P.", False, "Table 2")]),
            ("Tomorrow", "Sun 20 Dec", "#F4F1ED", [("1058", "Fruit tart", "10:00", "R.C.", False, None)]),
            ("Mon 21 Dec", "", "#F4F1ED", [("1061", "Lychee cake", "12:00", "L.V.", False, None)])]
    cw = 168
    for i, (t, sub, bg, cards) in enumerate(cols):
        x = 48 + i * (cw + 10)
        o.append(f'<rect x="{x}" y="148" width="{cw}" height="320" rx="12" fill="{bg}"/>')
        o.append(f'<text x="{x+14}" y="174" font-size="14" font-weight="700" fill="{INK}">{t}</text><text x="{x+cw-14}" y="174" font-size="11.5" fill="{MUTE}" text-anchor="end">{sub}</text>')
        for j, (oid, name, when, ini, late, tbl) in enumerate(cards):
            y = 190 + j * 100
            o.append(f'<rect x="{x+10}" y="{y}" width="{cw-20}" height="88" rx="10" fill="#FFFFFF" stroke="{LINE}"/>')
            o.append(f'<text x="{x+22}" y="{y+24}" font-size="13" font-weight="700" fill="{INK}">#{oid}</text><text x="{x+cw-22}" y="{y+44}" font-size="12" fill="{MUTE}" text-anchor="end">{when}</text>')
            o.append(f'<text x="{x+22}" y="{y+44}" font-size="13" fill="{INK}">{name}</text>')
            o.append(f'<circle cx="{x+32}" cy="{y+66}" r="11" fill="#E9EEFB"/><text x="{x+32}" y="{y+69}" font-size="8.5" font-weight="700" fill="#24398A" text-anchor="middle">{ini}</text>')
            if tbl:
                o.append(pill(x+52, y+52, tbl, w=78))
            if late:
                o.append(f'<rect x="{x+cw-96}" y="{y+9}" width="76" height="22" rx="11" fill="#141B45"/><text x="{x+cw-58}" y="{y+24}" font-size="11" font-weight="700" fill="#FFFFFF" text-anchor="middle">Late 3 min</text>')
    # mini floor: only today's orders sit at tables
    I = Iso(745, 250, 15)
    o.append(f'<text x="640" y="128" font-size="14" font-weight="700" fill="{INK}">On the floor</text>')
    o.append(f'<text x="640" y="148" font-size="12" fill="{MUTE}">Only orders due today sit at a table</text>')
    o.append(floor(I, 0, 0, 8, 8))
    for i, (tx, ty, lab) in enumerate([(1.2, 1.2, "#1052"), (4.6, 4.2, "#1055")]):
        o.append(I.box(tx, ty, 0, 2.2, 2.2, 1.6, "#EDE8E2", top="#FFFFFF"))
        o.append(I.box(tx+0.7, ty+0.7, 1.6, 0.9, 0.9, 0.5, "#FFFFFF"))
        x, y = I.P(tx+1.1, ty+1.1, 3.2); o.append(pill(x-30, y-14, lab, w=62))
    o.append(f'<text x="745" y="420" font-size="12" fill="{MUTE}" text-anchor="middle">Tomorrow and later wait on the board</text>')
    return wrap(900, 560, "".join(o), "Separate pre-order board",
                "Pre-orders move off the tables onto their own board, grouped by pickup date. Cards move to a table on the day.")

# ---------------------------------------------------------------- 5 TV stats
def tv():
    o = []
    o.append(f'<rect x="60" y="86" width="780" height="420" rx="22" fill="#2E2A33"/>')
    o.append(f'<rect x="354" y="506" width="192" height="14" rx="4" fill="#B8BBC0"/><rect x="420" y="496" width="60" height="12" fill="#C3C5C8"/>')
    o.append(f'<text x="90" y="124" font-size="14" font-weight="700" fill="#FFFFFF">Kitchen TV</text><text x="810" y="124" font-size="12" fill="#C9D4F5" text-anchor="end">Today, 15:03  ·  Initials only</text>')
    def card(x, y, w, h, label):
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#FFFFFF"/><text x="{x+18}" y="{y+26}" font-size="12" font-weight="700" fill="{MUTE}">{label}</text>'
    o.append(card(90, 142, 230, 120, "TODAY'S SALES"))
    o.append(f'<text x="108" y="212" font-size="40" font-weight="700" fill="{INK}">$1,284</text><text x="108" y="240" font-size="13" font-weight="600" fill="{GREEN_D}">+12% vs last Saturday</text>')
    o.append(card(90, 276, 230, 200, "KPIS"))
    for i, (k, v, c) in enumerate([("Orders today", "38", INK), ("Avg prep time", "42 min", INK), ("On-time pickup", "94%", GREEN_D), ("Late now", "1", "#141B45")]):
        y = 318 + i * 38
        o.append(f'<text x="108" y="{y}" font-size="13" fill="{INK}">{k}</text><text x="302" y="{y}" font-size="15" font-weight="700" fill="{c}" text-anchor="end">{v}</text>')
        if i < 3: o.append(f'<line x1="108" y1="{y+14}" x2="302" y2="{y+14}" stroke="{LINE}"/>')
    o.append(card(336, 142, 244, 334, "BEST SELLING TODAY"))
    best = [("Kampot pepper caramel", 14), ("Rose wedding cake", 6), ("Mondulkiri honey tart", 5), ("Fruit tart", 4), ("Birthday cake", 3)]
    for i, (n, v) in enumerate(best):
        y = 190 + i * 56
        o.append(f'<text x="354" y="{y}" font-size="13" fill="{INK}">{n}</text><text x="562" y="{y}" font-size="13" font-weight="700" fill="{INK}" text-anchor="end">{v}</text>')
        o.append(f'<rect x="354" y="{y+10}" width="208" height="8" rx="4" fill="#EEEBE7"/><rect x="354" y="{y+10}" width="{208*v/14:.0f}" height="8" rx="4" fill="{"#3450B0" if i == 0 else "#A9BCF3"}"/>')
    o.append(card(596, 142, 214, 334, "NEXT PICKUPS"))
    for i, (ini, num, w, late) in enumerate([("S.K.", "#1052", "15:00", True), ("D.P.", "#1055", "17:30", False), ("S.O.", "#1038", "now", False)]):
        y = 176 + i * 56
        o.append(f'<circle cx="626" cy="{y+16}" r="15" fill="#E9EEFB"/><text x="626" y="{y+20}" font-size="10" font-weight="700" fill="#24398A" text-anchor="middle">{ini}</text>')
        o.append(f'<text x="650" y="{y+21}" font-size="14" font-weight="700" fill="{INK}">{num}</text><text x="794" y="{y+21}" font-size="13" fill="{"#141B45" if late else MUTE}" font-weight="{700 if late else 400}" text-anchor="end">{w}</text>')
    o.append(f'<text x="614" y="380" font-size="11.5" fill="{MUTE}">Sales, best sellers and KPIs are</text><text x="614" y="396" font-size="11.5" fill="{MUTE}">sample numbers for this draft.</text>')
    return wrap(900, 560, "".join(o), "Kitchen TV with live stats",
                "Today's sales, best sellers and KPIs beside the pickup queue. Customers shown as initials only.")


def autofit(fn):
    def run():
        svg = fn(0, 0, 100)
        xs = []; ys = []
        for m in re.finditer(r'points="([^"]+)"', svg):
            for pt in m.group(1).split():
                x, y = pt.split(','); xs.append(float(x)); ys.append(float(y))
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        k = min(740 / w, 390 / h)
        S = 100 * k
        ox = 450 - (max(xs) + min(xs)) / 2 * k
        oy = 305 - (max(ys) + min(ys)) / 2 * k
        return fn(ox, oy, S)
    return run

import os
out = "/mnt/user-data/outputs/drafts"
for n, f in [("1-roller-door", autofit(roller)), ("2-supplier-truck", autofit(truck)), ("3-delivery-bike", autofit(bike)), ("4-preorder-board", board), ("5-tv-stats", tv)]:
    open(f"{out}/{n}.svg", "w").write(f())
print(os.listdir(out))
