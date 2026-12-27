# 2. Take a new order

**Page:** New Order. **Who:** cashier or admin with the `new-order` page.

```mermaid
flowchart TB
    A["Open New Order"] --> B["Choose currency: USD or KHR<br/>(no automatic conversion)"]
    B --> C["Set quantity and tap product / add-on cards<br/>or add a custom item with name + price<br/>same item/variant increases its cart row"]
    C --> D["Adjust quantities in the cart"]
    D --> E["Customer phone (optional)"]
    E --> F{"Phone matches a<br/>previous customer?"}
    F -- yes --> G["Name + location filled in automatically"]
    F -- no --> H["Type name / location"]
    G & H --> I["Order type"]
    I --> I1["Walk-in"]
    I --> I2["Advance order<br/>set pickup date/time"]
    I --> I3["Custom cake<br/>flavor, size, inscription + pickup time"]
    I1 & I2 & I3 --> J["Channel"]
    J --> J1["Walk-in → pickup"]
    J --> J2["Grab → delivery"]
    J --> J3["Other"]
    J1 & J2 & J3 --> K["Optional adjustments"]
    K --> K1["Delivery fee<br/>enter amount inline"]
    K --> K2["Discount<br/>fixed amount or % of items subtotal"]
    K1 & K2 --> L["Amount paid now + method<br/>cash / card terminal / other<br/>(0 = pay later, part = deposit)"]
    L --> M["Notes → Save order"]
    M --> N{"Client + server validate"}
    N -- "item has no price in this currency" --> X1["Error: pick another currency or item"]
    N -- "not enough linked stock" --> X2["Error: 'Not enough stock for …'"]
    N -- "discount > subtotal, percent > 100<br/>or paid > total" --> X3["Error: correct the amount or percentage"]
    N -- OK --> O["Receipt with order number BP-yyyyMMdd-XXXXXX<br/>status = new; cart cleared"]
    N -- "device offline" --> P["Receipt shows 'Pending sync'<br/>see 09-working-offline"]
```

## How totals are validated and saved

```
subtotal  = Σ (unit price × quantity)          prices come from the catalog, not the screen
discount  = fixed amount, or rounded(subtotal × percent ÷ 100)
tax       = (subtotal − discount) × tax rate    tax rate is set in Settings
total     = subtotal − discount + tax + delivery fee
balance   = total − payments received
```

A percentage discount is calculated from the items subtotal before tax. The client converts it to a currency amount before saving; the server receives and validates that amount, so the existing order and stock data format is unchanged. The percentage must be a whole number from 0 to 100, and the resulting discount cannot exceed the items subtotal.

The checkout stays in the cart flow on desktop so it cannot cover item rows. On phones, the cart item list scrolls independently and the compact checkout footer stays pinned while collapsed; opening it places payment controls in the page flow and scrolls them into view.

Adding the same catalog item and variant again increases its existing cart quantity. Different catalog items or variants remain separate rows; custom items merge only when both name and price match.

## Rules to know

- An order needs **at least one item**.
- Each catalog item must have a price in the chosen currency.
- A discount can be entered as a fixed amount or as a whole-number percentage; invalid values must be corrected before saving.
- A **Grab** order is always delivery, and a **walk-in** order is always pickup.
- Products linked to stock (for example ready-made cakes) **reserve stock** as soon as the order is saved.
- Customers are remembered by phone number from past orders. There is no separate customer list to maintain.
- Before saving, the cashier can correct or clear an adjustment or remove cart lines; validation failures do not save an order or reserve stock.
