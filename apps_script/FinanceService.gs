const EXPENSE_CATEGORIES_ = [
  "rent",
  "utilities",
  "staff_wages",
  "general_packaging_supplies",
  "marketing",
  "equipment_maintenance",
  "other"
];

function getFinanceWorkspace(sessionToken) {
  requirePageAccess_(sessionToken, "expenses");
  ensureSchema_();
  const expenses = readTable_("Expenses").sort(function(a, b) {
    return String(b.date).localeCompare(String(a.date)) ||
      String(b.created_at).localeCompare(String(a.created_at));
  }).slice(0, 200);
  const settlements = readTable_("CourierSettlements").sort(function(a, b) {
    return String(b.date).localeCompare(String(a.date)) ||
      String(b.created_at).localeCompare(String(a.created_at));
  }).slice(0, 200);
  const orders = readTable_("Orders").filter(function(order) {
    return order.status !== "cancelled";
  }).sort(function(a, b) {
    return String(b.created_at).localeCompare(String(a.created_at));
  }).slice(0, 150).map(function(order) {
    return {
      id: order.id,
      order_number: order.order_number,
      date: String(order.created_at || "").slice(0, 10),
      currency: order.currency,
      delivery_fee_minor: Number(order.delivery_fee_minor || 0),
      status: order.status
    };
  });
  return {
    expenses: expenses,
    courier_settlements: settlements,
    orders: orders,
    exchange_rate_khr_per_usd: getSettings_().khr_per_usd,
    generated_at: nowIso_()
  };
}

function createExpense(payload, requestId, sessionToken) {
  const actor = requirePageAccess_(sessionToken, "expenses");
  return runIdempotent_(requestId, "createExpense", function(idempotencyKey) {
    const values = payload || {};
    const currency = choice_(values.currency, ["USD", "KHR"], "currency");
    const category = choice_(values.category, EXPENSE_CATEGORIES_, "expense category");
    const date = requiredExpenseDate_(values.date);
    const amountMinor = parseMoneyMinor_(values.amount, currency);
    if (amountMinor <= 0) throw new Error("Enter an expense amount greater than zero.");
    const paymentStatus = choice_(values.payment_status || "paid", ["paid", "unpaid"], "payment status");
    const paidBy = paymentStatus === "paid"
      ? choice_(values.paid_by, ["Business Cash", "Bank/ABA", "Owner 1", "Owner 2"], "paid by")
      : "";
    const rate = validFinanceRate_();
    const row = {
      id: idempotencyKey,
      date: date,
      category: category,
      description: requiredText_(values.description, "description", 180),
      amount_minor: amountMinor,
      currency: currency,
      amount_usd_minor: toUsdMinor_(amountMinor, currency, rate),
      exchange_rate_khr_per_usd: rate,
      paid_by: paidBy,
      receipt_ref: optionalText_(values.receipt_ref, "receipt reference", 120),
      payment_status: paymentStatus,
      paid_at: paymentStatus === "paid" ? nowIso_() : "",
      created_by: actor.id,
      created_at: nowIso_(),
      notes: optionalText_(values.notes, "notes", 500)
    };
    appendRows_("Expenses", [row]);
    bumpDataVersion_();
    return row;
  }, actor);
}

function createCourierSettlement(payload, requestId, sessionToken) {
  const actor = requirePageAccess_(sessionToken, "expenses");
  return runIdempotent_(requestId, "createCourierSettlement", function(idempotencyKey) {
    const values = payload || {};
    const date = requiredExpenseDate_(values.date);
    const courierName = requiredText_(values.courier_name, "courier or driver name", 120);
    const currency = choice_(values.currency, ["USD", "KHR"], "currency");
    const courierFeeMinor = parseMoneyMinor_(values.courier_fee, currency);
    if (courierFeeMinor <= 0) throw new Error("Enter a courier fee greater than zero.");

    const orderId = optionalText_(values.order_id, "order", 80);
    const order = orderId ? findById_("Orders", orderId) : null;
    if (orderId && !order) throw new Error("That order could not be found. Refresh and try again.");
    if (order && order.status === "cancelled") throw new Error("A cancelled order cannot have a courier payout.");
    if (order && readTable_("CourierSettlements").some(function(row) { return String(row.order_id) === orderId; })) {
      throw new Error("A courier settlement is already recorded for this order.");
    }

    let customerPassThroughMinor = 0;
    if (order) {
      if (order.currency !== currency) {
        throw new Error("Use the same currency as the selected order so its delivery fee can be reconciled.");
      }
      customerPassThroughMinor = Number(order.delivery_fee_minor || 0);
      if (customerPassThroughMinor > courierFeeMinor) {
        throw new Error("The customer delivery fee is greater than the courier fee. Check the order before recording this payout.");
      }
    }
    const shopCoveredMinor = courierFeeMinor - customerPassThroughMinor;
    const rate = validFinanceRate_();
    const paymentStatus = choice_(values.payout_status || "paid", ["paid", "unpaid"], "payout status");
    const paymentMethod = paymentStatus === "paid"
      ? choice_(values.payment_method, ["cash", "bank", "qr", "other"], "payment method")
      : "";
    const orderNumber = order ? String(order.order_number || "") : "";
    const row = {
      id: idempotencyKey,
      order_id: orderId,
      order_number_snapshot: orderNumber,
      date: date,
      courier_name: courierName,
      currency: currency,
      courier_fee_minor: courierFeeMinor,
      customer_pass_through_minor: customerPassThroughMinor,
      shop_covered_minor: shopCoveredMinor,
      shop_covered_usd_minor: toUsdMinor_(shopCoveredMinor, currency, rate),
      exchange_rate_khr_per_usd: rate,
      payout_status: paymentStatus,
      paid_at: paymentStatus === "paid" ? nowIso_() : "",
      payment_method: paymentMethod,
      receipt_ref: optionalText_(values.receipt_ref, "receipt reference", 120),
      created_by: actor.id,
      created_at: nowIso_(),
      notes: optionalText_(values.notes, "notes", 500)
    };
    appendRows_("CourierSettlements", [row]);
    bumpDataVersion_();
    return row;
  }, actor);
}

function requiredExpenseDate_(value) {
  const date = String(value || "").trim();
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date) || isNaN(new Date(date + "T00:00:00Z").getTime())) {
    throw new Error("Enter a valid expense date.");
  }
  return date;
}

function validFinanceRate_() {
  const rate = Number(getSettings_().khr_per_usd || 0);
  if (!Number.isFinite(rate) || rate <= 0) throw new Error("Set the USD to KHR exchange rate in Settings first.");
  return rate;
}

function toUsdMinor_(amountMinor, currency, rate) {
  return currency === "USD" ? amountMinor : Math.round(Number(amountMinor) * 100 / rate);
}
