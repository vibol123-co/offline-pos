# Isometric voxel drawing
- Use a consistent projected grid: screen x = originX + (gridX-gridY)*tileHalfWidth; screen y = originY + (gridX+gridY)*tileHalfHeight - gridZ*heightStep.
- Draw top, left and right faces as polygons. Use top lightest, lit side medium, shadow side darkest. Keep palette relationships consistent across objects.
- Group each movable character or object in its own SVG `<g>` and preserve its transform origin.
- Draw back-to-front by depth; avoid accidental occlusion of faces, heads, and labels.
- MagicaVoxel or Figma may be used for design exploration; SVG code is preferred for surgical edits to existing HTML boards.
