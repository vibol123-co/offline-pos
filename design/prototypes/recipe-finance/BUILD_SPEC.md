# Bakery POS: build spec for Expenses, Recipes home and Recipe builder

Draft for review. Version 1, 31 Dec 2026.

This pack hands three approved drafts to the next build session. It explains what each page does, how it should behave, and exactly which sheet columns it reads and writes.

| File | What it is |
|---|---|
| `BUILD_SPEC.md` | This document |
| `Expense_A.svg` | Expense entry page draft (animated, loops every 10 s) |
| `Recipes_Home.svg` | Recipes front page draft ("My recipes") |
| `Recipe_B.svg` | Recipe builder and costing page draft |

Open the SVGs in a browser to watch the interaction. They are **references for layout and behaviour only**. Do not embed them, and do not copy their colours or fonts if the app already has a theme (see section 2). All names, prices and amounts in them are sample data.

---

## 1. Context

- The POS is a Google Apps Script web app (HtmlService) with all data in Google Sheets.
- Money is stored in **minor units** (`*_minor`, cents for USD). Quantities are stored in **milli units** (`*_milli`, so 1 kg = 1,000,000 milli-grams if the base unit is grams, or 1,000 milli-each).
- The exchange rate comes from `Settings` (key `khr_per_usd`, currently 4,000) and is **saved on each row** (`exchange_rate_khr_per_usd`), so old rows never change when the rate changes.
- Page access is controlled by `StaffAccess.allowed_pages_json`. The existing page keys are `dashboard`, `new-order`, `orders`, `products`, `suppliers`, `stock`, `reports`, `settings` and `expenses`.

### Where the three pages live

| Draft | Page key | Route | Who |
|---|---|---|---|
| Expense_A | `expenses` (already exists in the cashier's list) | `expenses` | Cashier, admin |
| Recipes_Home | `recipes` (new) | `recipes` | Admin (owners) |
| Recipe_B | `recipes` (same key) | `recipes/edit?product_id=…` or `recipes/new` | Admin (owners) |

Add `recipes` to the admin's `allowed_pages_json` and to the navigation. Cashiers should not see costs or margins.

---

## 2. Use the existing theme and shared objects first

The current app may already have a theme (CSS variables, fonts, spacing) and shared objects (header, navigation, buttons, cards, chips, toasts, modals, a `google.script.run` wrapper, formatters). **Before writing any UI code:**

1. Read the repo and list what already exists: theme file or CSS variables, shared components or partials (`include()` templates), JS helpers (money formatting, currency conversion, request IDs, error handling), and server helpers (sheet access, `RequestLog`, `AuditLog`, locking).
2. Map each draft element to an existing one using the table below. Only build a new shared component when nothing fits, and add it to the shared folder so other pages can use it.
3. Keep the drafts' **layout, wording and behaviour**; take **colours, type, radii and shadows from the existing theme**. The draft palette in Appendix A is only a fallback.

| Draft element | Reuse if it exists | Otherwise build (shared) |
|---|---|---|
| Page header, nav, page title | App shell / header partial | — |
| Primary and secondary buttons | Theme buttons | `Button` |
| Picture tile (Expense categories) | Card component | `Tile` (icon, label, sub-label, selected state) |
| Chips (usual amounts, paid by, filters) | Chip / pill | `Chip` (default, selected, disabled) |
| Size / Cost and Name / % kept switch | Segmented control | `SegmentedToggle` |
| Recipe cards on the home page | Card component | `RecipeCard` |
| Toast ("Saved…") | Toast / snackbar | `Toast` |
| Duplicate warning | Inline alert / banner | `ConfirmBanner` (title, text, two actions) |
| Price slider | Range input styled by theme | `PriceSlider` |
| Drag and drop | — | `DragSource` / `DropZone` (pointer events, works with touch) |
| Amount box | Theme input | `AmountInput` (`inputmode="decimal"`, currency toggle) |
| Money and number formats | Existing formatter | `fmtMoney(minor, currency)`, `fmtQty(milli, unit)` |

Accessibility for every new component: keyboard reachable, visible focus, text labels (never colour alone), and a non-drag fallback (tap item, then tap target) for drag and drop.

---

## 3. Page: Expense entry (`Expense_A.svg`)

### Purpose
Let a non-finance owner or cashier log an operating cost in a few taps. Ingredients are **not** logged here: they go through Purchases (`PurchaseReceipts` and `PurchaseLines`), otherwise they would be counted twice.

### Layout
- **Left**
  - Eight picture tiles (4 × 2). Seven are the Expenses categories: Rent, Utilities, Staff Wages, Packaging & Supplies (General), Marketing, Equipment/Maintenance, Other. Show short labels on the tiles, but save the exact category text.
  - The eighth tile is **Repeat last**, which copies the most recent entry into the form.
  - Under each tile: "This month $X".
  - Under the tiles: a "December so far" bar split by category.
- **Right: form**
  - For (category chip), Date (defaults to today), Amount box with USD/KHR toggle and the converted dollar line.
  - Usual amounts chips, Paid by chips, Note, Receipt photo, Save button, Paid/Unpaid toggle.
- **Right: lower half**
  - **Bills due** list.
  - **Recent** list (latest entries).
- **No keypad.** The amount box opens the phone's number keyboard (`inputmode="decimal"`) or takes normal typing on a PC.

### Behaviour
1. **Tapping a tile** selects the category. It shows the usual-amount chips for that category and suggests a note.
2. **Usual amounts** (up to 3 chips):
   - (a) "Same as last month": the amount of the most recent row in this category last month.
   - (b, c) The two most common amounts in this category over the last 90 days.
   - Each chip shows the amount with its currency. Tapping one fills the amount and sets the currency.
3. **Amount box:** typing updates "= $X.XX at {rate} riel per dollar" live when the currency is KHR.
4. **Paid by:** Business Cash (default), Bank/ABA, Owner 1, Owner 2.
5. **Receipt:** optional photo saved to a private Drive folder. The file ID goes into `receipt_ref`. OCR is a later phase (section 7).
6. **Bills due:**
   - Lists active recurring bills (new `RecurringBills` sheet, section 6).
   - A bill shows as **not logged** if no Expenses row exists for its category and month that is linked to the bill.
   - Tapping a bill fills category, usual amount, currency and note ("Electricity, December").
   - After save, the bill shows "Paid today, 168,000 riel" with a tick.
   - Order: overdue first, then due soonest.
7. **Duplicate check (before saving):** show the `ConfirmBanner` if a row exists with the same category and same amount and currency in the **last 3 days** (configurable).
   - Text: "Looks like a duplicate. Electricity, 168,000 riel was saved 2 minutes ago."
   - Actions: **Show it** scrolls to and highlights that row in Recent. **Save anyway** saves.
8. **Recent:** the last 5 entries (description or category, date, paid by, amount). The new row slides in on top. A row can be opened to edit, or deleted by an admin only (soft delete via a `notes` flag or a new `removed_at` column; see section 6).
9. **After save:**
   - Toast "Saved: {description}, {amount}".
   - The tile's month total, the month bar, Bills due and Recent all update.
   - The form clears but keeps the date.

### Validation
- **Category:** required.
- **Amount:** greater than 0. USD up to 2 decimals. KHR in whole riel, rounded to `Settings.khr_rounding_riel` (100).
- **Date:** cannot be in the future.
- **Paid by:** required.

### Data: reads
| Need | Source |
|---|---|
| Categories | Fixed list above (or a Settings key if you prefer it editable) |
| Month totals per category, month bar | `Expenses.amount_usd_minor` where `date` is in the current month, grouped by `category`, excluding removed rows |
| Usual amounts | `Expenses` for the category: last month's latest row, plus the most common `amount_minor` + `currency` in the last 90 days |
| Recent | Latest 5 `Expenses` rows by `created_at` |
| Bills due | `RecurringBills` (new), joined to `Expenses` for the current month |
| Rate | `Settings.khr_per_usd`, `Settings.khr_rounding_riel` |

### Data: writes (one row in `Expenses`)
| Column | Value |
|---|---|
| `id` | New UUID |
| `date` | Selected date (yyyy-mm-dd) |
| `category` | Exact category text |
| `description` | Note, or the bill name, or the category name if empty |
| `amount_minor` | USD: cents. KHR: follow the convention already used in `Payments` and `OwnerLedger` (check whether KHR is stored as whole riel or riel × 100; use the same) |
| `currency` | `USD` or `KHR` |
| `amount_usd_minor` | USD: same as `amount_minor`. KHR: `round(riel / rate × 100)` |
| `exchange_rate_khr_per_usd` | Rate at save time |
| `paid_by` | `Business Cash`, `Bank/ABA`, `Owner 1` or `Owner 2` |
| `receipt_ref` | Drive file ID or blank |
| `payment_status` | `paid` (default) or `unpaid` |
| `paid_at` | Now if paid, else blank |
| `created_by` | Current staff ID (from the session) |
| `created_at` | Now (ISO) |
| `notes` | Bill ID if logged from Bills due (for example `bill:<id>`), or blank |

If `paid_by` is Owner 1 or Owner 2, also add an `OwnerLedger` row (`transaction_type` = a reimbursement type, same amounts), so money owed back to owners is tracked. Confirm the exact type name with the owners.

### Acceptance checks
- [ ] A cashier logs a KHR utility bill in 3 taps from Bills due, and the row has the correct `amount_usd_minor` and saved rate.
- [ ] The duplicate banner appears for the same category and amount within 3 days, and "Save anyway" still saves.
- [ ] Month totals match a manual sum of `Expenses.amount_usd_minor` for the month.
- [ ] Works on a phone in portrait: tiles collapse to 2 columns, and the form goes below the tiles.

---

## 4. Page: Recipes home (`Recipes_Home.svg`)

### Purpose
Show every product's cost, price and margin on one screen, and point out which ones need attention.

### Layout
- **Header:** "My recipes", a one-line summary ("4 recipes. Average kept 51%. 2 need attention."), a search box and a **+ New recipe** button.
- **Filter chips:** All (n), Needs attention (n).
- **Sort switch:** Name | % kept. Sorting by % kept puts the ones needing attention first, then lowest % kept.
- **One card per active product:**
  - Cake thumbnail (`Products.image` if set, otherwise a placeholder).
  - Name, size and category.
  - **Costs**, **Sell at** and **You keep %**.
  - A bar with a dashed mark at the target margin.
  - "Costed {date}".
  - One flag chip.
- **Last card:** "New recipe" (start from scratch, or copy an existing one).

### Flags (one per card, in this priority)
1. **Not costed:** the product has no `Recipes_BOM` rows. The card shows "No ingredients yet" and an **Add ingredients** button.
2. **Price rose:** an ingredient's latest unit cost from `PurchaseLines` is higher than the cost used at the last costing by more than 5% (configurable). The chip reads "{Item} up {n}%".
3. **Below target:** `gross_margin_basis_points` is below `Settings.target_margin_basis_points` (new). The chip reads "Below {target}% target".

"Needs attention" means any flag.

### Behaviour
- **Hovering or tapping a card** shows **Edit recipe** and **Re-cost now**.
  - Edit opens the builder with the saved costs.
  - Re-cost opens it with today's ingredient costs already applied.
- **Search** filters by product name.
- **New recipe** opens `recipes/new`, which shows a product picker for active products that have no recipe, or links to create a product.

### Data: reads
| Card field | Source |
|---|---|
| Name, size, category, image, price | `Products` (`active` = true, `removed_at` blank) |
| Costs, keep %, costed date | Latest `ProductCostHistory` row per `product_id` by `effective_from` (then `created_at`): `total_unit_cost_usd_minor`, `gross_margin_basis_points`, `effective_from` |
| Not costed | No `Recipes_BOM` rows for the product |
| Price rose | For each BOM line: latest unit cost from `PurchaseLines` (section 6.2) vs `Recipes_BOM.latest_unit_cost_minor` |
| Target | `Settings.target_margin_basis_points` (new, suggested 5000) |

This page writes nothing.

### Acceptance checks
- [ ] Each card matches its latest ProductCostHistory row.
- [ ] Changing a PurchaseLines price above the threshold makes the "up n%" flag appear on every product that uses that item.
- [ ] Cashiers cannot open this page.

---

## 5. Page: Recipe builder (`Recipe_B.svg`)

### Purpose
Build or edit a product's recipe by dragging ingredients onto the layers of a cake, see the cost update live, sort the cost list by size or cost, set a selling price with a slider, and save a new cost record.

### Layout
- **Top bar**
  - Recipe picker (dropdown of products, each showing its "% kept" or "not costed").
  - **+ New recipe** button.
  - "Last costed {date}".
- **Left: Pantry**
  - Tiles for active `InventoryItems`, each showing a swatch, name and latest unit cost ("$9.00/kg", "$0.12 each").
  - The pantry is **not sorted** by size or cost: it stays alphabetical, or grouped by `InventoryItems.category`.
  - A search box is recommended once there are more than 12 items.
- **Centre: the cake**
  - Drop zones: **Topping**, **Filling**, **Base**, plus a **Packaging** tray below.
  - Packaging items (`item_type` = `Direct Packaging`) can only be dropped on the tray. Ingredients go on the layers.
- **Right: cost panel**
  - "Cake costs $X".
  - **Size | Cost** switch that sorts the cost list:
    - Size sorts by quantity used (within the same unit; see section 8).
    - Cost sorts by line cost, highest first.
  - Each line shows a swatch, item name, a bar sized by the active sort, and the quantity or cost.
  - **Price slider:** "Sell at $X", "You keep $Y (Z%)". Range from cost × 1.2 to cost × 4, rounded to $0.50 steps.
  - **Save new cost** button.

### Behaviour
1. **Picking a recipe** loads its `Recipes_BOM` lines onto the layers and into the cost list, and puts the slider at `Products.price_usd_minor`.
2. **Dropping a pantry item** on a layer opens a small quantity popover:
   - It shows the amount and unit, defaulting to the last amount used for that item.
   - It adds or updates a line, and the cost updates at once.
   - Tapping a line lets you edit its quantity or remove it.
   - Non-drag fallback: tap the pantry item, then tap the layer.
3. **Live cost** = sum of line costs, split into ingredient cost and packaging cost.
4. **Slider is a "what-if" only.** It never changes the menu price by itself. Saving with a different price asks: "Also change the menu price from $18.00 to $22.00?" with the options **Keep menu price** or **Update menu price**.
5. **Save new cost:**
   - Replaces the product's `Recipes_BOM` lines.
   - Appends one `ProductCostHistory` row.
   - Updates `Products.price_usd_minor` only if the owner chose Update.
   - Shows the toast "Saved. New cost $10.16, reason: Recipe update".
6. **Re-cost now** (from the home page) refreshes every line's `latest_unit_cost_minor` from `PurchaseLines` before showing the page. The change reason is pre-filled as "{Item} price increase" when one item caused most of the change, otherwise "Cost refresh".

### Data: reads
| Need | Source |
|---|---|
| Recipe picker list | `Products` (active) + latest `ProductCostHistory` per product |
| Pantry | `InventoryItems` (`active` = true): `id`, `name`, `category`, `base_unit` |
| Latest unit cost per item | `PurchaseLines` (section 6.2) |
| Saved recipe | `Recipes_BOM` where `product_id` = selected |
| Current price | `Products.price_usd_minor` |

### Data: writes
**`Recipes_BOM`**: replace all rows for the product (delete the old ones, then insert one row per line).

| Column | Value |
|---|---|
| `id` | New UUID |
| `product_id`, `product_name` | Selected product |
| `inventory_item_id`, `item_name` | Dropped item |
| `item_type` | `Ingredient` or `Direct Packaging` (from the drop zone) |
| `qty_used_milli` | Quantity × 1,000 in the item's base unit |
| `unit` | `InventoryItems.base_unit` |
| `latest_unit_cost_minor` | Cost per base unit at save time (section 6.2) |
| `currency` | `USD` |
| `line_cost_minor` | `round(qty_used_milli / 1000 × latest_unit_cost_minor)` |
| `last_updated` | Now |
| `layer` (new, optional) | `topping`, `filling`, `base` or `packaging` |

**`ProductCostHistory`**: append one row.

| Column | Value |
|---|---|
| `id` | New UUID |
| `product_id`, `product_name` | Selected product |
| `effective_from` | Now |
| `ingredient_cost_usd_minor` | Sum of Ingredient lines |
| `direct_packaging_cost_usd_minor` | Sum of Direct Packaging lines |
| `total_unit_cost_usd_minor` | Sum of both |
| `selling_price_usd_minor` | Menu price after save (old or updated) |
| `gross_margin_usd_minor` | Price − total cost |
| `gross_margin_basis_points` | `round((price − cost) / price × 10000)` |
| `change_reason` | Chosen or pre-filled reason (Recipe update, {Item} price increase, Cost refresh, Price change) |
| `created_at` | Now |

**`Products`**: update `price_usd_minor` (and `updated_at`) only when the owner chose **Update menu price**.

New orders should store the latest `ProductCostHistory.id` in `OrderItems.cost_history_id` and the unit cost in `OrderItems.unit_cost_usd_minor`, so past order costs stay correct after a re-cost. Check whether order creation already does this.

### Acceptance checks
- [ ] Editing Cheese cake and adding strawberries produces correct BOM rows and one new ProductCostHistory row with the right totals and basis points.
- [ ] The slider alone never changes `Products.price_usd_minor`.
- [ ] A packaging item cannot be dropped on a cake layer.
- [ ] The Size/Cost switch reorders the cost list, not the pantry.
- [ ] Works with touch and with the tap-then-tap fallback.

---

## 6. Data wiring details

### 6.1 Server functions (Apps Script)
Follow the existing patterns in the repo for naming, the `google.script.run` wrapper, request IDs and errors. Suggested functions:

| Function | Used by | Notes |
|---|---|---|
| `getExpensePage(monthIso)` | Expense entry | Returns categories, month totals, the usual amounts map, recent 5, bills due and the rate |
| `checkExpenseDuplicate(payload)` | Expense entry | Returns the matching row or null |
| `saveExpense(payload, requestId)` | Expense entry | Validates, writes Expenses (and OwnerLedger if an owner paid), logs |
| `uploadReceipt(base64, mimeType)` | Expense entry | Saves to a private Drive folder and returns the file ID |
| `getRecipesHome()` | Recipes home | Products + latest cost + flags + summary |
| `getRecipeEditor(productId, recost)` | Recipe builder | Recipe lines, pantry with latest costs, price, last costed date |
| `saveRecipe(productId, lines, priceDecision, reason, requestId)` | Recipe builder | Replaces BOM, appends ProductCostHistory, optionally updates Products |

For every write:
- Use `LockService.getScriptLock()`.
- Check `RequestLog` for the `requestId` so a double tap or retry does not write twice (the app already uses `RequestLog`).
- Add an `AuditLog` row (`createExpense`, `saveRecipe`, `updateProductPrice`).
- Check the user's `allowed_pages_json` **on the server**, not only in the UI.

### 6.2 Latest unit cost per inventory item
- **Source:** the most recent `PurchaseLines` row for the `inventory_item_id`, by `created_at`.
- **Formula:** `unit_cost_minor_per_base_unit = total_cost_minor / (quantity_base_milli / 1000)`.
  - Example from the sheet: Sugar, 12,000 milli-each for 2,500 minor = $0.2083 per base unit.
  - Keep extra precision (for example as a float, or minor × 100) and round only line totals.
- **KHR purchases:** convert to USD with the rate saved on that purchase. If the purchase stored no rate, use the Settings rate at the purchase date.
- **No purchase yet:** fall back to the latest `SupplierPriceQuotes` row (`price_minor / package_quantity_milli × 1000`). Otherwise show "No price yet" and block saving until a cost is entered.

### 6.3 New sheet and settings needed
| Item | Columns / value | Why |
|---|---|---|
| `RecurringBills` sheet | `id`, `name`, `category`, `usual_amount_minor`, `currency`, `due_day` (1–31), `active`, `created_at`, `updated_at` | Bills due list on the expense page |
| `Settings.target_margin_basis_points` | `5000` | Target line and "Below target" flag |
| `Settings.price_rise_alert_basis_points` | `500` | "Price rose" flag threshold (5%) |
| `Settings.duplicate_window_days` | `3` | Expense duplicate check |
| `Recipes_BOM.layer` (optional column) | `topping`, `filling`, `base`, `packaging` | Keeps cake layers when a recipe reopens; without it, layers are rebuilt from `item_type` only |
| `Expenses.removed_at` (optional column) | ISO date | Soft delete instead of deleting rows |

---

## 7. Later phase: receipt OCR (not in this build)
- **Plan:** use the Cloud Vision API (`DOCUMENT_TEXT_DETECTION`) from Apps Script via `UrlFetchApp`, with `ScriptApp.getOAuthToken()` and the `cloud-platform` scope.
- **What it does:** suggests amount, date and shop, and the user confirms before saving.
- **Before using it:** this needs a standard Google Cloud project with billing, and approval as a new cloud service. Under SBI rules, check IS 14 and IS 26 and submit the New Third-Party form first.
- **Keys:** never put API keys in code, sheets or GitHub. Use OAuth or Script Properties.

---

## 8. Decisions and known gaps
1. **Size sort mixes units.** grams, ml and pieces do not compare. Sort by size within each unit group (g, ml, each), or default to Cost.
2. **Prices in the sheet are test values.** `Products.price_usd_minor` is 250 ($2.50) for 1 kg cakes. Real prices are needed before margins mean anything.
3. **KHR minor units.** Confirm how KHR amounts are stored today in `Payments` and `OwnerLedger`, and use the same rule everywhere.
4. **Owner reimbursement type.** Confirm the `OwnerLedger.transaction_type` value for "owner paid a business expense".
5. **Sample data quality.** The sheet's `RequestLog` shows three products all created with the name "Cheese cake", but `Products` has different names. Check that product renames are saved correctly before relying on names in `Recipes_BOM.product_name`.

---

## 9. Security and housekeeping (do before building)
1. **`StaffAccess` stores passwords in plain text** (the `password` column).
   - Remove them from the sheet.
   - Rotate those passwords.
   - Store only a salted hash (for example SHA-256 with a per-user salt via `Utilities.computeDigest`, or move to Google sign-in).
   - Do not copy the sheet with passwords into any repo or chat.
2. **Personal data:** customer names and phones in `Orders`, and emails in `AuditLog` and `StaffAccess`, should not appear on these pages or in logs.
3. **Receipts folder:** keep it private to owners.
4. **Server-side checks:** validate every input on the server, and check page permissions on the server.
5. **Policy:** follow SBI IS 19 Secure Development for the code and repo.

---

## 10. Build order
1. Theme and shared components audit (section 2). Write down the mapping table for this repo.
2. Data: add the new Settings keys, the `RecurringBills` sheet and optional columns. Write the latest-unit-cost helper (section 6.2) with a unit test on the Sugar example.
3. **Expense entry** page, server functions, duplicate check. Test on a phone.
4. **Recipes home** (read only).
5. **Recipe builder**: picker, pantry, drop zones, cost panel, sort, slider, save flow with the price confirmation.
6. Permissions, `RequestLog` idempotency, `AuditLog`, locks.
7. Walk through every acceptance check above with test data, then with the owners.

---

## Appendix A: draft visual tokens (fallback only)
Use these only where the app has no theme value.

| Token | Value | Used for |
|---|---|---|
| Background | `#F4F1ED` | Page |
| Surface | `#FFFFFF` / `#FAF8F5` | Cards, tiles |
| Line | `#E4DFD9` | Borders |
| Ink / muted | `#2E2A33` / `#7F7770` | Text |
| Primary | `#3450B0` (dark `#24398A`, light `#E9EEFB`) | Buttons, selected states |
| Alert | `#141B45` | Flags, duplicate banner |
| Accent | `#C9A47C` | Warm details |
| Radius | 12–18 px cards, 999 px chips | |
| Type | DM Sans or Inter, 13–15 px body, 24–28 px titles | |

## Appendix B: draft text to keep
- **Expense entry:** "What did you pay for?", "Tap a picture. Ingredients go in Purchases, not here.", "Usual amounts", "Bills due", "Recent", "Looks like a duplicate", "Show it", "Save anyway".
- **Recipes home:** "My recipes", "Needs attention", "Below 50% target", "{Item} up {n}%", "No ingredients yet", "Re-cost now".
- **Recipe builder:** "Choose a recipe to edit", "Drop on a layer", "Cake costs", "You keep", "Save new cost", "Also change the menu price from {old} to {new}?".
