---
applyTo: "src/nima_analytics/**,tests/test_*analytics*.py,docs/ANALYTICS_BUILD_PLAN.md,data/sample/**"
---

# Nima Analytics rules

- Follow `docs/ANALYTICS_BUILD_PLAN.md` phase by phase.
- The first output is `dist/analytics.html` with inline Bokeh resources.
- No authentication, roles, editing, write-back or POS navigation link in the first build.
- Use integer minor units and UTC-to-Asia/Phnom_Penh conversion once during load.
- `metrics.py` is pure and mutation-free; charts receive computed DataFrames.
- Group items by `OrderItems.name_snapshot` and count revenue only for completed orders.
- Use neutral fallbacks for unknown statuses and categories.
- Tests come before metrics/money implementation and cover empty, one-row and large synthetic datasets.
