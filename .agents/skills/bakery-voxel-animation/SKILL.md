---
name: bakery-voxel-animation
description: create and edit isometric voxel bakery illustrations and animated svg/html boards; apply three-tone block shading, character walk cycles, timing and easing, css keyframes, optional gsap or motion timelines, and order-status-driven javascript animation. use for bakery live kitchen, order journey, cashier payment feedback, and similar interactive kitchen scenes.
---
# Bakery voxel animation

## Workflow
1. Inspect existing HTML/SVG/CSS and README before editing. Preserve scene geometry, existing characters, animation timing, and file structure unless requested otherwise. Save edited copies, never claim remote files were changed without a write-capable connector.
2. Map the requested change to the relevant character, SVG group, state, and existing timeline. For the bakery example, use `Live kitchen.html` and `Order journey.html`; payment success is a cashier event, not a perpetual revenue claim.
3. For new isometric blocks, follow `references/voxel.md`. Use a consistent grid and three face tones; retain layering and SVG viewBox coordinates.
4. For movement, follow `references/animation.md`. Favor transform/opacity, stage motion in a local group, synchronize animation duration with the existing loop, and respect reduced-motion preferences.
5. For fixed browser-preview loops, prefer SVG + CSS keyframes without external dependencies. For state-driven animation, follow `references/state.md`; use vanilla JS first, GSAP or Motion only if the project already uses them or the user requests them.
6. Make the smallest patch possible. Keep labels as real SVG text for accessibility and crisp scaling. Do not add pills, backgrounds, or decorative elements unless asked.
7. Validate XML/HTML structure, inspect the scene where rendering tools are available, test one complete animation loop and reduced-motion behavior, and deliver updated HTML and an optional project ZIP.

## Project-specific example
For a successful cashier payment, show green `+$23` text above the cashier, briefly rise and fade, without a background pill. Trigger on actual payment-success events if live data exists; otherwise label it as a demo loop. Do not imply payment processing is implemented.
