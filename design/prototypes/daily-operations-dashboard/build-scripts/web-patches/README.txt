Web page patches (applied on top of the exported browser preview)

1_patch_ui.py      zoom/pan, detail card, sample data (ORDERS array), dark mode, reduced motion, CSS classes
2_patch_scene.py   scene additions: roller door, supplier truck, supplier + stock clerk animation,
                   wall TV + pre-order board (clickable), delivery bay + small bike, +$45 above cashier,
                   pre-orders removed from tables, scene viewBox widened
3_patch_panels.py  board and TV popups, date fixes

Run order: 1, 2, 3. Each script reads and writes /home/claude/work/*.html (edit the paths at the top for your machine).
Not yet ported into make_voxel_live.py or the .dc.html canvases: the scene changes live only in the browser preview.
