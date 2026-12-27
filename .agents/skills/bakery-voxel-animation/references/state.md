# Order-state animation mapping
- Use an explicit finite state model, for example: new -> confirmed -> baking -> decorating -> ready -> picked_up; add cancelled and delivery branches as appropriate.
- Keep business state independent of rendering. A status update changes one canonical order record, then maps to station, character action, and visual badge.
- Example mapping: confirmed -> cashier acknowledgement; baking -> oven chef loading; decorating -> decorator piping; ready -> packer placing box; picked_up -> customer handoff.
- Treat payment_success as an event, not an order status. Fire a one-shot floating `+$23` only when the payment event arrives. Avoid duplicate animations from repeated polling by tracking event IDs.
- Vanilla JS pattern: `renderOrder(order)` updates SVG groups; `animateEvent(event)` plays a one-shot Web Animations API or CSS class animation; remove/restart class only for new events.
- Test out-of-order status changes, cancelled orders, repeated events, multiple simultaneous orders, and empty data.
