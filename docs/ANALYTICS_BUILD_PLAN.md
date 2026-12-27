# Nima Analytics Page — Build Plan

## 1. Goal

Build a read-only, interactive analytics page for the bakery POS.

- Generate one self-contained HTML file at `dist/analytics.html`.
- It must open directly from disk and work offline.
- Use Python, pandas, openpyxl and Bokeh only; no paid service or web server.
- No login, roles, editing, write-back or authentication.
- Keep current data and charts compatible as the dataset grows.

## 2. Repository decisions

| Topic | Adopted direction |
|---|---|
| Project integration | Add analytics modules under `src/nima_analytics/` alongside the existing `src/bakery_pos/` package. |
| Python | Use the repository's Python 3.12 environment; analytics dependencies are separate from current runtime dependencies. |
| Brand | Use **Nima Analytics** only until the owner confirms whether this is a separate product name or should match **Nemo Bakes**. |
| Primary chart library | Bokeh static HTML with inline JavaScript and resources. |
| Optional renderer | Altair remains optional and is not part of the first build. |
| Data source | Excel export copied to `data/sample/pos_export.xlsx`, matching the repository's existing `data/` layout. |
| Time zone | UTC input converted to `Asia/Phnom_Penh` before daily bucketing. |
| Currencies | Preserve stored USD/KHR truth and add an explicit mixed-currency conversion policy before launch. |

## 3. Potential misses to resolve before build

1. **Export workbook is present.** `Untitled spreadsheet (1).xlsx` has been copied to `data/sample/pos_export.xlsx` for sample analysis; keep a refresh workflow before production builds.
2. **Brand mismatch.** The plan says Nima, while production currently says Nemo Bakes. The standalone mockup should use the plan's name only after owner confirmation.
3. **One package or two.** The existing project uses `pyproject.toml`, `src/bakery_pos/` and `src/bakery_pos.egg-info/`. Decide whether analytics is a separate package or a subpackage before adding dependencies.
4. **Revenue currency basis is not decided.** KHR orders need an order-level exchange-rate policy rather than silently using today's rate.
5. **Payment totals need order matching.** Payments must be matched to completed orders in range, with duplicate/failed payment rows excluded according to `status = completed`.
6. **Mixed daily currencies need a conversion path.** Default to USD as stored truth and convert display values using the order rate or configured rate without mutating source data.
7. **Static file refresh.** Define how the workbook refreshes before generation and whether the build runs manually or from Windows Task Scheduler.
8. **Output ownership.** `dist/` must be git-ignored, and the standalone file must not be linked from POS production or mockup navigation yet.
9. **Synthetic test data.** The 5-order sample is too small for layout and interaction stress tests. Add generated data for empty, 1-row and 1,000-row cases.
10. **Lighthouse target may require manual validation.** The plan can require accessibility, but the score cannot be guaranteed without an actual Chrome/Lighthouse run.
11. **Bokeh static linking limits.** DateRangeSlider and box selection can work in static HTML with CustomJS, but live data refresh will require the later `bokeh serve` mode.

## 4. Project structure

```text
nima-analytics/
├─ .github/copilot-instructions.md
├─ README.md
├─ requirements.txt
├─ config.toml
├─ data/sample/pos_export.xlsx
├─ src/nima_analytics/
│  ├─ __init__.py
│  ├─ config.py
│  ├─ sources/base.py
│  ├─ sources/excel.py
│  ├─ sources/sqlite.py
│  ├─ model.py
│  ├─ metrics.py
│  ├─ money.py
│  ├─ charts/base.py
│  ├─ charts/bokeh_charts.py
│  ├─ charts/altair_charts.py
│  ├─ page_bokeh.py
│  ├─ page_altair.py
│  ├─ strings.py
│  └─ build.py
├─ dist/
└─ tests/
```

For this repository, use the same root instead of a nested `nima-analytics/` directory:

```text
src/nima_analytics/
data/sample/pos_export.xlsx
dist/analytics.html
```

## 5. Data contract

Only these sheets are used:

| Sheet | Columns used |
|---|---|
| Orders | id, order_number, status, currency, subtotal_minor, discount_minor, tax_minor, delivery_fee_minor, total_minor, order_channel, fulfillment_method, created_at |
| OrderItems | order_id, name_snapshot, variant, quantity, unit_price_minor, line_total_minor |
| Payments | order_id, amount_minor, currency, method, status, paid_at |
| OrderStatusHistory | order_id, status, changed_at |
| Products | name, category, price_usd_minor, size, active |
| InventoryItems, StockLevels, PurchaseReceipts, PurchaseLines, Suppliers, StockMovements | headers listed in the export; stock uses thousandth units |
| Settings | key, value |

Validation rules:

1. Required sheets and columns must exist; failures name the sheet and column.
2. Money remains integer minor units. No float arithmetic for money.
3. Parse timestamps with pandas in UTC, then convert once to `Asia/Phnom_Penh`.
4. Empty customer fields are normal and must not cause a validation failure.
5. Group top items by `name_snapshot`, never `catalog_item_id`.
6. Unknown statuses, methods and currencies must appear with neutral fallback colours and labels.

## 6. Metric definitions

- **Orders:** all orders created in the inclusive local date range.
- **Completed / cancelled:** counts by status.
- **Revenue:** completed `total_minor` only.
- **Average order:** revenue divided by completed orders, rounded half up to one minor unit.
- **Payments recorded:** completed payments for completed orders in range.
- **Missing payment:** completed orders with no completed payment; report count and total minor value.
- **Revenue by day:** completed revenue and cancelled revenue per local day, filling missing days with zero.
- **Top items:** units and revenue for completed orders, grouped by `name_snapshot`.
- **Payment split:** completed order revenue by payment method; no completed payment becomes "Not recorded".
- **Order pipeline:** status-history rows for orders created in range.
- **Stock:** on-hand thousandths divided by 1000, compared with low-stock threshold thousandths.
- **Purchases:** purchase line totals by supplier plus latest receipt date.

## 7. Currency and money rules

- USD minor units are cents.
- KHR minor units are whole riel.
- Store values as integers.
- Format only at the presentation edge.
- Convert USD to KHR using `khr_per_usd` and `khr_rounding_riel`.
- `format_usd(1750) == "$17.50"`.
- `usd_to_khr(4000, 4000, 100) == 160000`.
- `format_khr(160000) == "160,000 KHR"`.

## 8. Page layout

The standalone mockup follows the supplied screenshot:

- 272 px left filter rail.
- Date range, currency, status, fulfillment, item filters and actions.
- KPI row for revenue, orders, average order and payments recorded.
- Revenue-by-day chart with completed/cancelled bars.
- Top-items bars and payment-split donut.
- Order-pipeline bars and stock/purchase summary.
- Sortable/filterable orders table.
- Mobile breakpoint below 900 px with the filter rail above the content.
- Keyboard-visible focus and text alternatives for every status colour.

The standalone mockup is not linked from the POS Dashboard or More menu yet. The mockup `loadAnalyticsData()` function is the source-adapter seam: replace it with Excel/Sheets loading later while preserving the order record shape. The visual handoff uses `analytics-mockup-A-bokeh-v2-premium.png` when that file is available to the workspace.

## 9. Future-proofing

- Use a `DataSource` Protocol for Excel, SQLite or API sources.
- Keep metrics pure and independent of plotting and file access.
- Pass computed DataFrames into the chart layer.
- Embed at most 5,000 latest orders in the HTML by default.
- Put timezone, currency, colours, output path and row limits in config.
- Inline Bokeh JavaScript for offline use.
- Unknown values must not crash the page.
- Live updates remain possible with `bokeh serve` later.

## 10. Build phases

Each phase ends with passing tests and a short commit message.

### Phase 0 — Environment and library check

Create the virtual environment and folder skeleton. Write a standalone Bokeh spike using `resources="inline"`, `BoxSelectTool`, `DataTable` and `DateRangeSlider`. Acceptance: open offline and selecting bars highlights table rows.

### Phase 1 — Data layer

Implement model, Excel source, protocol, SQLite stub and typed config. Add timestamp conversion and required-column validation tests.

### Phase 2 — Money and metric test-first implementation

Implement money functions and every metric in section 6. Test the sample expected values and edge cases with synthetic data.

### Phase 3 — Bokeh chart components

Implement revenue, top items, payment split and pipeline charts. Add KPI and stock HTML/CSS components. Smoke-test empty, 1-row and 1,000-row inputs.

### Phase 4 — Page and linked interactions

Build the filter rail, widgets, linked filtering, box selection, reset, CSV export and static HTML CLI. Acceptance: filters update the page and match the sample metrics.

### Phase 5 — Responsive and hand-off polish

Add responsive layout below 900 px, keyboard focus, strings and documentation. Add a clean-machine build guide and embedding instructions.

### Phase 6 — Optional Altair renderer

Add an Altair renderer only after Bokeh is complete. Reuse the same metrics and data model.

## 11. Project rules

- Use Python 3.12 in this repository; do not introduce a second project folder unless approved.
- One self-contained HTML output, inline Bokeh JS, no server required.
- No authentication, roles or write-back.
- Money is integer minor units only; format in `money.py`.
- Timestamps are UTC until converted once to `Asia/Phnom_Penh`.
- Metrics are pure functions and must not mutate input tables.
- Charts receive computed DataFrames.
- Group items by `name_snapshot`, never catalog IDs.
- Completed orders define revenue; cancelled orders are separate.
- All UI text is centralized and unknown values use neutral fallbacks.
- Run tests before finishing each phase.
