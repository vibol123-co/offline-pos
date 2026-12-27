# Animation craft and implementation
- Apply timing, spacing, anticipation, follow-through, arcs, squash/stretch sparingly, staging, and secondary action from the classic twelve animation principles.
- Walk cycles: alternate foot swing, slight vertical body bob, and phase-offset arms; anchor feet to the ground plane. Avoid moving shadows with the body bob.
- Use CSS keyframes for deterministic loops. Prefer `transform` and `opacity`; group related moving parts and coordinate percentages against a single cycle duration.
- For cashier payment feedback, trigger the floating amount at payment confirmation, hold readable for about 0.5-1 second, rise 15-30 SVG units, then fade. Use plain green text if requested.
- Add `@media (prefers-reduced-motion: reduce)` rules to suppress nonessential looping motion while retaining key status information.
- For JS timelines, choose GSAP or Motion when already available; do not silently add network/CDN dependencies to offline HTML.
