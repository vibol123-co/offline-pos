function getReports(payload, sessionToken) {
  const actor = requirePageAccess_(sessionToken, "reports");
  ensureSchema_();
  const fromMs = parseReportDateMs_(payload && payload.from);
  const toMs = parseReportDateMs_(payload && payload.to);
  const toEndMs = toMs === null ? null : toMs + 24 * 60 * 60 * 1000;
  preloadTables_(actor.role === "admin"
    ? ["Orders", "StockMovements", "AuditLog", "InventoryItems", "StockLevels"]
    : ["Orders", "StockMovements", "InventoryItems", "StockLevels"]);
  const orders = readTable_("Orders").filter(function(order) {
    const created = new Date(order.created_at).getTime();
    return (fromMs === null || created >= fromMs) &&
      (toEndMs === null || created < toEndMs) &&
      order.status !== "cancelled";
  });
  const totals = { USD: { orders: 0, sales_minor: 0 }, KHR: { orders: 0, sales_minor: 0 } };
  orders.forEach(function(order) {
    if (!totals[order.currency] || order.status !== "completed") {
      return;
    }
    const netSalesMinor = Math.max(0, Number(order.subtotal_minor || 0) - Number(order.discount_minor || 0));
    totals[order.currency].orders += 1;
    totals[order.currency].sales_minor += netSalesMinor;
  });
  const completedOrderCount = totals.USD.orders + totals.KHR.orders;
  const movements = readTable_("StockMovements");
  const activity = actor.role === "admin"
    ? readTable_("AuditLog").filter(function(entry) {
      const occurred = new Date(entry.occurred_at).getTime();
      return (fromMs === null || occurred >= fromMs) &&
        (toEndMs === null || occurred < toEndMs);
    }).sort(function(left, right) {
      return String(right.occurred_at).localeCompare(String(left.occurred_at));
    }).slice(0, 200)
    : [];
  return {
    totals: totals,
    order_count: completedOrderCount,
    non_cancelled_order_count: orders.length,
    low_stock_count: getStockSnapshot_().filter(function(item) { return item.is_low; }).length,
    movement_count: movements.filter(function(movement) {
      const occurred = new Date(movement.occurred_at).getTime();
      return (fromMs === null || occurred >= fromMs) &&
        (toEndMs === null || occurred < toEndMs);
    }).length,
    staff_activity: activity
  };
}

function parseReportDateMs_(value) {
  if (!value) return null;
  const text = String(value).trim();
  if (!text) return null;
  if (/^\d{4}-\d{2}-\d{2}$/.test(text)) {
    return shopDayStartMs_(text);
  }
  const parsed = new Date(text);
  if (isNaN(parsed.getTime())) {
    throw new Error("Report date range is invalid.");
  }
  return parsed.getTime();
}
