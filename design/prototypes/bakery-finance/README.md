# Bakery finance design drafts

Standalone pages for review:

- `Finance dashboard.html` — overview concept, kept in place.
- `Monthly statement.html` — statement-first monthly P&L with an interactive voxel kitchen.
- `Recipe studio.html` — drag-and-drop batch builder, fixed-cost calculation, cost history, and cost-flow maps.

The statement and Recipe Studio contain synthetic design examples. They are not connected to the POS or Google Sheets.

## Money flow

```text
OrderItems: qty x selling price - discounts ───────────────> Net sales
Payments: completed collections ───────────────────────────> Cash collected (separate)

Fixed product cost (manual or calculated from recipe)
OrderItems: qty sold x cost snapshot ──────────────────────> COGS

Net sales - COGS = Gross profit
Gross profit - rent - payroll - utilities - delivery
            - marketing - non-ingredient supplies ─────────> Net profit
```

For a recipe version, ingredient and packaging component costs sum to batch cost; batch cost divided by sellable yield gives a fixed cost per piece. A product can also be assigned a fixed cost directly without recipe detail. At sale time, snapshot the selected product cost on the order line so later price changes do not rewrite historical COGS.

Ingredient and packaging receipts increase stock and create dated purchase-cost history. Their purchase is visible in cash movement; it is not also charged as an operating expense. COGS uses the fixed product cost when the item sells. Non-ingredient supplies such as cleaning or office items are operating expenses when used. Packaging included in a product cost should not be expensed twice. Customer delivery fees and courier costs should be tracked separately.

## Cost history approach

1. Keep inventory receipt costs as append-only dated entries with item, base quantity, base unit, currency, unit cost, supplier/receipt reference, and recorded date.
2. Keep each recipe as a version. Recipe component rows snapshot their quantity and unit cost; changing a recipe, yield, or chosen ingredient price makes a new version rather than overwriting the old one.
3. Keep effective-dated product costs. When an order is placed, store both the unit-cost snapshot and the cost-history/version ID on its order item.
4. Choose one inventory valuation method for actual stock (for example, weighted average or FIFO) and apply it consistently. Compare actual purchase/stock value to standard recipe cost separately as a variance; do not silently change old orders.

## Tables added to the sample workbook

`data/sample/pos_export.xlsx` now includes:

- `Recipes`: one row per recipe version, linked to a catalog product, with yield and batch/per-piece cost.
- `RecipeIngredients`: one row per ingredient or packaging component in a recipe version, including quantity, unit-cost snapshot, line cost, and cost-history reference.
- `InventoryCostHistory`: dated cost records for ingredient and packaging stock items.
- `ProductCostHistory`: effective-dated fixed per-piece costs, with source recipe/version when calculated.
- `OrderItems` has proposed `unit_cost_minor_snapshot` and `product_cost_history_id` columns for future POS integration. Existing historical lines remain blank because their old cost is unknown.

The workbook also has eight sample ingredient/packaging inventory items with matching stock levels and opening movements. Its Brownie example uses one kg flour ($1.20), 0.5 kg butter ($4.00), 0.4 kg sugar ($0.60), 0.6 kg chocolate ($6.00), and 20 sleeves ($3.60). Batch cost is $15.40; yield is 20 pieces; fixed product cost is $0.77 each. Generic checkout paper bags stay in packaging inventory and are tracked as fulfillment expense when issued. Chocolate history shows $9.50/kg in November and $10.00/kg in December.

Recipe Studio loads a matching local example. Drag a pantry item onto the burger-like stack, edit component quantities, change the yield, select an item to inspect its cost history, or add a dated cost entry. “Save recipe version” stores a snapshot in the current browser session.

## Existing workbook limitations

The source export has sales, payments, purchase lines, and stock movement records, but no expense/payroll ledger and no existing per-product standard costs. The original workbook sample has five orders (four completed, one cancelled), 13 order lines, two payment rows, and one original purchase receipt/line. The added demo inventory/cost rows are explicitly for this design review.

## Preview

When the standalone local server is running from this folder:

- Recipe Studio: `http://127.0.0.1:8766/Recipe%20studio.html`
- Monthly statement: `http://127.0.0.1:8766/Monthly%20statement.html`
- Dashboard: `http://127.0.0.1:8766/Finance%20dashboard.html`
