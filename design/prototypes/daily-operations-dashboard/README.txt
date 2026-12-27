Bakery live kitchen - design files

browser-preview/   Open these in any browser. Animations play; zoom, pan and tap-for-details
                   only work inside Claude's design canvas.
design-files/      The original design-canvas boards (Main = live kitchen, Journey = order journey)
                   and canvas.json. These need the canvas runtime, so use them as source or reference.
build-scripts/     Python scripts that generate the boards:
                   python3 make_voxel_live.py OUT && python3 make_journey.py OUT
                   (writes OUT/project/Main.dc.html and Journey.dc.html)

Draft for review. Order numbers and initials are sample data.

---- Update (Dec 2026)
browser-preview/Live kitchen.html is now the latest version (interactive: zoom, detail cards, board and TV popups).
The first version is kept as "Live kitchen (v1 original).html".
design-files/drafts/ holds the five sketch sheets (roller door, truck, bike, pre-order board, TV stats).
build-scripts/web-patches/ holds the scripts that produced the new version (see its README.txt).
