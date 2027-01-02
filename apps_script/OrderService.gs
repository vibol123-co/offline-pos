// ---- Loading data in sections ---------------------------------------------------------------
// The website asks only for the sections the open page needs, then fetches the rest in the
// background. Each section lists the pages that may see it.
const SECTION_PAGES_ = {
  catalog: ["new-order", "products", "stock"],
  orders: ["dashboard", "orders"],
  customers: ["new-order"],
  stock: ["dashboard", "stock"],
  suppliers: ["suppliers", "stock"],
  staff: ["settings"]
};
const SECTION_TABLES_ = {
  catalog: ["Products", "ProductCategories", "AddOns", "InventoryItems"],
  orders: ["Orders", "OrderItems", "Payments", "OrderStatusHistory"],
  customers: ["Orders"],
  stock: ["InventoryItems", "StockLevels"],
  suppliers: ["Suppliers"],
  staff: ["StaffAccess"]
};
const ORDER_HISTORY_MAX_DAYS_ = 31;
const ORDER_HISTORY_PAGE_SIZE_ = 300;

function getSections(sectionNames, options, sessionToken) {
  ensureSchema_();
  if (options && options.fresh) clearSharedTableCache_();
  const staff = getCurrentStaff_(sessionToken);
  return buildSections_(staff, sectionNames, options || {});
}

// names: sections the caller needs now. options.optional: extra sections to include only if
// they are already in the server cache (free to send, so the website skips a later call).
function buildSections_(staff, sectionNames, options) {
  const opts = options || {};
  const names = (Array.isArray(sectionNames) ? sectionNames : Object.keys(SECTION_PAGES_))
    .filter(function(name) { return canSeeSection_(staff, name); });
  const optional = (Array.isArray(opts.optional) ? opts.optional : []).filter(function(name) {
    return names.indexOf(name) === -1 && canSeeSection_(staff, name);
  });
  const sections = readSectionCache_(names.concat(optional), opts);
  const missing = names.filter(function(name) { return !sections[name]; });
  computeSections_(missing, opts).forEach(function(entry) {
    sections[entry.name] = entry.data;
  });
  return {
    currentUser: staff,
    settings: getSettings_(),
    sections: sections,
    shopToday: shopDateString_(new Date()),
    generatedAt: nowIso_()
  };
}

// Builds sections from the sheet (one batch read) and stores them in the server cache.
function computeSections_(names, options) {
  if (!names.length) return [];
  const tables = ["Settings"];
  names.forEach(function(name) { tables.push.apply(tables, SECTION_TABLES_[name]); });
  preloadTables_(tables);
  const version = dataVersion_();
  const toCache = {};
  const result = names.map(function(name) {
    const data = computeSection_(name, options);
    const serialized = JSON.stringify(data);
    if (serialized.length < 95000) toCache[sectionCacheKey_(name, options, version)] = serialized;
    return { name: name, data: data };
  });
  try {
    if (Object.keys(toCache).length) {
      CacheService.getScriptCache().putAll(toCache, SECTION_CACHE_SECONDS_);
    }
  } catch (error) {
    console.warn("Could not cache page data: " + error.message);
  }
  return result;
}

function computeSection_(name, options) {
  if (name === "catalog") {
    return {
      products: readTable_("Products"),
      productCategories: listProductCategories_(),
      addOns: readTable_("AddOns"),
      inventoryItems: readTable_("InventoryItems").filter(isActive_)
    };
  }
  if (name === "orders") return getStartupOrders_(options.ordersFrom, options.ordersTo);
  if (name === "customers") return { customers: getCustomerDirectory_() };
  if (name === "stock") return { stock: getStockSnapshot_() };
  if (name === "suppliers") return { suppliers: readTable_("Suppliers").filter(isActive_) };
  if (name === "staff") return { staffAccess: listStaffAccessRecords_() };
  throw new Error("Unknown data section: " + name);
}

function listProductCategories_() {
  const byName = {};
  readTable_("ProductCategories").filter(isActive_).forEach(function(category) {
    const name = String(category.name || "").trim();
    if (name) byName[name.toLocaleLowerCase()] = name;
  });
  readTable_("Products").forEach(function(product) {
    const name = String(product.category || "").trim();
    if (name && !byName[name.toLocaleLowerCase()]) byName[name.toLocaleLowerCase()] = name;
  });
  return Object.keys(byName).map(function(key) { return byName[key]; })
    .sort(function(a, b) { return a.localeCompare(b); });
}

function requireProductCategory_(value) {
  const requested = requiredText_(value, "category", 80);
  const category = listProductCategories_().find(function(name) {
    return name.toLocaleLowerCase() === requested.toLocaleLowerCase();
  });
  if (!category) throw new Error("Select an existing product category or create a new one.");
  return category;
}

function createProductCategory(payload, requestId, sessionToken) {
  const actor = requirePageAccess_(sessionToken, "products");
  return runIdempotent_(requestId, "createProductCategory", function(idempotencyKey) {
    const name = requiredText_(payload.name, "category name", 80);
    const duplicate = listProductCategories_().some(function(existing) {
      return existing.toLocaleLowerCase() === name.toLocaleLowerCase();
    });
    if (duplicate) throw new Error("That product category already exists.");
    const now = nowIso_();
    const category = { id: idempotencyKey, name: name, active: true, created_at: now, updated_at: now };
    appendRows_("ProductCategories", [category]);
    return category;
  }, actor);
}

function sectionCacheKey_(name, options, version) {
  let key = "sec_v" + SCHEMA_VERSION_ + "_" + version + "_" + name;
  if (name === "orders") {
    const range = normalizeOrderRange_(options.ordersFrom, options.ordersTo);
    key += "_" + range.from + "_" + range.to;
  }
  return key;
}

function readSectionCache_(names, options) {
  const found = {};
  if (!names.length) return found;
  const version = dataVersion_();
  const keys = names.map(function(name) { return sectionCacheKey_(name, options, version); });
  const cached = CacheService.getScriptCache().getAll(keys);
  names.forEach(function(name, index) {
    const value = cached[keys[index]];
    if (!value) return;
    try {
      found[name] = JSON.parse(value);
    } catch (error) {
      // Ignore a damaged cache entry; it is rebuilt from the sheet.
    }
  });
  return found;
}

// Fills the server cache for every section while the user is still typing their password, so
// the sign-in call afterwards has everything ready.
function warmSections_(options) {
  const all = Object.keys(SECTION_PAGES_);
  const cached = readSectionCache_(all, options);
  computeSections_(all.filter(function(name) { return !cached[name]; }), options);
  readTable_("StaffAccess");
}

function canSeeSection_(staff, sectionName) {
  const pages = SECTION_PAGES_[sectionName];
  if (!pages) return false;
  if (sectionName === "staff") return staff.role === "admin";
  return staff.role === "admin" || pages.some(function(page) {
    return staff.allowed_pages.indexOf(page) !== -1;
  });
}

// Kept for older website versions: returns everything in the original shape.
function getAppData(sessionToken) {
  ensureSchema_();
  const staff = getCurrentStaff_(sessionToken);
  const data = buildSections_(staff, null, {});
  const sections = data.sections;
  const orders = sections.orders || { orders: [], openOrders: [] };
  return {
    currentUser: staff,
    staffAccess: sections.staff ? sections.staff.staffAccess : [],
    products: sections.catalog ? sections.catalog.products : [],
    addOns: sections.catalog ? sections.catalog.addOns : [],
    suppliers: sections.suppliers ? sections.suppliers.suppliers : [],
    inventoryItems: sections.catalog ? sections.catalog.inventoryItems : [],
    orders: orders.orders.concat(orders.openOrders),
    stock: sections.stock ? sections.stock.stock : [],
    settings: data.settings,
    backup: [],
    generatedAt: data.generatedAt
  };
}

// ---- Orders: startup range, open orders, history -------------------------------------------

function defaultOrderRange_() {
  const today = shopDateString_(new Date());
  const yesterday = shopDateString_(new Date(shopDayStartMs_(today) - 12 * 60 * 60 * 1000));
  return { from: yesterday, to: today };
}

function normalizeOrderRange_(from, to) {
  const fallback = defaultOrderRange_();
  const range = { from: from || fallback.from, to: to || fallback.to };
  const start = shopDayStartMs_(range.from);
  const end = shopDayStartMs_(range.to) + 24 * 60 * 60 * 1000;
  if (end <= start) throw new Error("The end date must be on or after the start date.");
  if ((end - start) / (24 * 60 * 60 * 1000) > ORDER_HISTORY_MAX_DAYS_) {
    throw new Error("Choose a range of " + ORDER_HISTORY_MAX_DAYS_ + " days or less.");
  }
  range.startMs = start;
  range.endMs = end;
  return range;
}

function getStartupOrders_(from, to) {
  const range = normalizeOrderRange_(from, to);
  const all = readTable_("Orders");
  const inRange = [];
  const openOlder = [];
  all.forEach(function(order) {
    const created = new Date(order.created_at).getTime();
    if (created >= range.startMs && created < range.endMs) {
      inRange.push(order);
    } else if (created < range.startMs && OPEN_ORDER_STATUSES.indexOf(order.status) !== -1) {
      openOlder.push(order);
    }
  });
  const hydrated = hydrateOrders_(inRange.concat(openOlder));
  const byNewest = function(left, right) {
    return String(right.created_at).localeCompare(String(left.created_at));
  };
  return {
    range: { from: range.from, to: range.to },
    orders: hydrated.slice(0, inRange.length).sort(byNewest),
    openOrders: hydrated.slice(inRange.length).sort(byNewest)
  };
}

function getOrderHistory(params, sessionToken) {
  requirePageAccess_(sessionToken, "orders");
  ensureSchema_();
  const options = params || {};
  const range = normalizeOrderRange_(options.from, options.to);
  const status = options.status ? choice_(options.status, ORDER_STATUSES, "status") : "";
  const offset = Math.max(0, Math.floor(Number(options.offset || 0)));
  const matches = readTable_("Orders").filter(function(order) {
    const created = new Date(order.created_at).getTime();
    return created >= range.startMs && created < range.endMs &&
      (!status || order.status === status);
  }).sort(function(left, right) {
    return String(right.created_at).localeCompare(String(left.created_at));
  });
  const totals = { USD: 0, KHR: 0 };
  let counted = 0;
  matches.forEach(function(order) {
    if (order.status === "cancelled") return;
    counted += 1;
    if (totals[order.currency] !== undefined) totals[order.currency] += Number(order.total_minor || 0);
  });
  const page = matches.slice(offset, offset + ORDER_HISTORY_PAGE_SIZE_);
  if (page.length) preloadTables_(["OrderItems", "Payments", "OrderStatusHistory"]);
  return {
    range: { from: range.from, to: range.to },
    status: status,
    total_count: matches.length,
    active_count: counted,
    totals_minor: totals,
    offset: offset,
    has_more: offset + page.length < matches.length,
    orders: hydrateOrders_(page)
  };
}

function hydrateOrders_(orders) {
  if (!orders.length) return [];
  preloadTables_(["OrderItems", "Payments", "OrderStatusHistory"]);
  const wanted = {};
  orders.forEach(function(order) { wanted[order.id] = true; });
  const group = function(tableName) {
    const byOrder = {};
    loadTable_(tableName).records.forEach(function(record) {
      if (!wanted[record.order_id]) return;
      (byOrder[record.order_id] = byOrder[record.order_id] || []).push(copyRecord_(record));
    });
    return byOrder;
  };
  const items = group("OrderItems");
  const payments = group("Payments");
  const histories = group("OrderStatusHistory");
  return orders.map(function(order) {
    return finishOrder_(order, items[order.id] || [], payments[order.id] || [], histories[order.id] || []);
  });
}

function finishOrder_(order, items, payments, histories) {
  order.items = items;
  order.payments = payments;
  order.status_history = histories.slice().sort(function(left, right) {
    return String(left.changed_at).localeCompare(String(right.changed_at));
  });
  order.amount_paid_minor = payments.filter(function(payment) {
    return payment.status === "completed";
  }).reduce(function(sum, payment) {
    return sum + Number(payment.amount_minor || 0);
  }, 0);
  order.balance_due_minor = Math.max(Number(order.total_minor) - order.amount_paid_minor, 0);
  return order;
}

// One order with its items, payments and history, found without reading whole tables.
function getOrder_(orderId, knownOrder) {
  const order = knownOrder || findById_("Orders", orderId);
  if (!order) {
    throw new Error("Order not found.");
  }
  return finishOrder_(
    order,
    findRowsByColumn_("OrderItems", "order_id", orderId),
    findRowsByColumn_("Payments", "order_id", orderId),
    findRowsByColumn_("OrderStatusHistory", "order_id", orderId)
  );
}

// ---- Customers -----------------------------------------------------------------------------

// Small phone directory sent to the website so the New order page can look up customers
// instantly without asking the server on every keystroke.
function getCustomerDirectory_() {
  const byPhone = {};
  readTable_("Orders").forEach(function(order) {
    const key = normalizePhoneForMatch_(order.customer_phone);
    if (key.length < 5) return;
    const entry = byPhone[key] || (byPhone[key] = {
      phone_key: key,
      customer_name: "",
      customer_phone: String(order.customer_phone),
      location: "",
      order_count: 0,
      last_order_at: "",
      name_at: "",
      location_at: ""
    });
    entry.order_count += 1;
    const created = String(order.created_at);
    if (created > entry.last_order_at) {
      entry.last_order_at = created;
      entry.customer_phone = String(order.customer_phone);
    }
    if (order.customer_name && created > entry.name_at) {
      entry.customer_name = order.customer_name;
      entry.name_at = created;
    }
    if (order.location && created > entry.location_at) {
      entry.location = order.location;
      entry.location_at = created;
    }
  });
  return Object.keys(byPhone).map(function(key) {
    const entry = byPhone[key];
    delete entry.name_at;
    delete entry.location_at;
    return entry;
  });
}

function findCustomerByPhone(phone, sessionToken) {
  requirePageAccess_(sessionToken, "new-order");
  ensureSchema_();
  const phoneKey = normalizePhoneForMatch_(requiredText_(phone, "phone", 40));
  if (phoneKey.length < 5) {
    return null;
  }
  const match = getCustomerDirectory_().find(function(entry) {
    return entry.phone_key === phoneKey;
  });
  return match || null;
}

function normalizePhoneForMatch_(phone) {
  return String(phone || "").replace(/\D/g, "");
}

// ---- Catalog -------------------------------------------------------------------------------

function createProduct(payload, requestId, sessionToken) {
  const actor = requirePageAccess_(sessionToken, "products");
  return runIdempotent_(requestId, "createProduct", function(idempotencyKey) {
    const now = nowIso_();
    const sku = nextHumanCode_("Products", "sku", "CAK");
    const record = {
      id: idempotencyKey,
      sku: sku,
      name: requiredText_(payload.name, "name", 120),
      category: requireProductCategory_(payload.category),
      size: optionalText_(payload.size, "size", 80),
      image: catalogImage_(payload.image),
      price_usd_minor: optionalMoney_(payload.price_usd, "USD"),
      price_khr_minor: optionalMoney_(payload.price_khr, "KHR"),
      inventory_item_id: optionalText_(payload.inventory_item_id, "inventory_item_id", 80),
      active: true,
      removed_at: "",
      created_at: now,
      updated_at: now
    };
    if (record.price_usd_minor === "" && record.price_khr_minor === "") {
      throw new Error("Enter a USD price, a KHR price, or both.");
    }
    if (record.inventory_item_id) {
      const linkedStockItem = findById_("InventoryItems", record.inventory_item_id);
      if (!linkedStockItem || !isActive_(linkedStockItem) || linkedStockItem.category !== "finished_product") {
        throw new Error("Products can only link to active finished-product stock items.");
      }
    }
    appendRows_("Products", [record]);
    return record;
  }, actor);
}

function createAddOn(payload, requestId, sessionToken) {
  const actor = requirePageAccess_(sessionToken, "products");
  return runIdempotent_(requestId, "createAddOn", function(idempotencyKey) {
    const now = nowIso_();
    const sku = nextHumanCode_("AddOns", "sku", "ADD");
    const record = {
      id: idempotencyKey,
      sku: sku,
      name: requiredText_(payload.name, "name", 120),
      price_usd_minor: optionalMoney_(payload.price_usd, "USD"),
      price_khr_minor: optionalMoney_(payload.price_khr, "KHR"),
      inventory_item_id: optionalText_(payload.inventory_item_id, "inventory_item_id", 80),
      active: true,
      removed_at: "",
      created_at: now,
      updated_at: now,
      image: catalogImage_(payload.image)
    };
    if (record.price_usd_minor === "" && record.price_khr_minor === "") {
      throw new Error("Enter a USD price, a KHR price, or both.");
    }
    if (record.inventory_item_id) {
      const linkedStockItem = findById_("InventoryItems", record.inventory_item_id);
      if (!linkedStockItem || !isActive_(linkedStockItem) ||
          !["accessory", "packaging"].includes(linkedStockItem.category)) {
        throw new Error("Add-ons can only link to active accessory or packaging stock items.");
      }
    }
    appendRows_("AddOns", [record]);
    return record;
  }, actor);
}

function updateProduct(productId, payload, requestId, sessionToken) {
  const actor = requireAdmin_(sessionToken);
  return runIdempotent_(requestId, "updateProduct", function() {
    const existing = findById_("Products", requiredText_(productId, "product id", 80));
    if (!existing || existing.removed_at) throw new Error("This product is no longer available to edit.");
    const record = Object.assign({}, existing, {
      name: requiredText_(payload.name, "name", 120),
      category: requireProductCategory_(payload.category),
      size: optionalText_(payload.size, "size", 80),
      image: catalogImage_(payload.image),
      price_usd_minor: optionalMoney_(payload.price_usd, "USD"),
      price_khr_minor: optionalMoney_(payload.price_khr, "KHR"),
      inventory_item_id: optionalText_(payload.inventory_item_id, "inventory_item_id", 80),
      updated_at: nowIso_()
    });
    validateCatalogPrices_(record);
    if (record.inventory_item_id) {
      const linkedStockItem = findById_("InventoryItems", record.inventory_item_id);
      if (!linkedStockItem || !isActive_(linkedStockItem) || linkedStockItem.category !== "finished_product") {
        throw new Error("Products can only link to active finished-product stock items.");
      }
    }
    upsertRows_("Products", [record]);
    return record;
  }, actor);
}

function updateAddOn(addOnId, payload, requestId, sessionToken) {
  const actor = requireAdmin_(sessionToken);
  return runIdempotent_(requestId, "updateAddOn", function() {
    const existing = findById_("AddOns", requiredText_(addOnId, "add-on id", 80));
    if (!existing || existing.removed_at) throw new Error("This add-on is no longer available to edit.");
    const record = Object.assign({}, existing, {
      name: requiredText_(payload.name, "name", 120),
      price_usd_minor: optionalMoney_(payload.price_usd, "USD"),
      price_khr_minor: optionalMoney_(payload.price_khr, "KHR"),
      inventory_item_id: optionalText_(payload.inventory_item_id, "inventory_item_id", 80),
      image: catalogImage_(payload.image),
      updated_at: nowIso_()
    });
    validateCatalogPrices_(record);
    if (record.inventory_item_id) {
      const linkedStockItem = findById_("InventoryItems", record.inventory_item_id);
      if (!linkedStockItem || !isActive_(linkedStockItem) ||
          !["accessory", "packaging"].includes(linkedStockItem.category)) {
        throw new Error("Add-ons can only link to active accessory or packaging stock items.");
      }
    }
    upsertRows_("AddOns", [record]);
    return record;
  }, actor);
}

function validateCatalogPrices_(record) {
  if (record.price_usd_minor === "" && record.price_khr_minor === "") {
    throw new Error("Enter a USD price, a KHR price, or both.");
  }
}

function setCatalogItemActive(itemType, itemId, active, requestId, sessionToken) {
  const actor = requireAdmin_(sessionToken);
  return runIdempotent_(requestId, "setCatalogItemActive", function() {
    const type = choice_(itemType, ["product", "addon"], "catalog item type");
    const tableName = type === "product" ? "Products" : "AddOns";
    const record = findById_(tableName, requiredText_(itemId, "catalog item id", 80));
    if (!record || record.removed_at) throw new Error("This catalog item is unavailable.");
    record.active = Boolean(active);
    record.updated_at = nowIso_();
    upsertRows_(tableName, [record]);
    return record;
  }, actor);
}

function removeCatalogItem(itemType, itemId, requestId, sessionToken) {
  const actor = requireAdmin_(sessionToken);
  return runIdempotent_(requestId, "removeCatalogItem", function() {
    const type = choice_(itemType, ["product", "addon"], "catalog item type");
    const tableName = type === "product" ? "Products" : "AddOns";
    const record = findById_(tableName, requiredText_(itemId, "catalog item id", 80));
    if (!record) throw new Error("Catalog item not found.");
    if (!record.removed_at) {
      record.active = false;
      record.removed_at = nowIso_();
      record.updated_at = record.removed_at;
      upsertRows_(tableName, [record]);
    }
    return record;
  }, actor);
}

function restoreCatalogItem(itemType, itemId, requestId, sessionToken) {
  const actor = requireAdmin_(sessionToken);
  return runIdempotent_(requestId, "restoreCatalogItem", function() {
    const type = choice_(itemType, ["product", "addon"], "catalog item type");
    const tableName = type === "product" ? "Products" : "AddOns";
    const record = findById_(tableName, requiredText_(itemId, "catalog item id", 80));
    if (!record || !record.removed_at) throw new Error("This catalog item is not removed.");
    record.active = true;
    record.removed_at = "";
    record.updated_at = nowIso_();
    upsertRows_(tableName, [record]);
    return record;
  }, actor);
}

// ---- Orders: saving ------------------------------------------------------------------------

function createOrder(payload, requestId, sessionToken) {
  const actor = requirePageAccess_(sessionToken, "new-order");
  return runIdempotent_(requestId, "createOrder", function(idempotencyKey) {
    if (!Array.isArray(payload.items) || !payload.items.length) {
      throw new Error("An order must contain at least one item.");
    }
    const currency = choice_(payload.currency || "USD", ["USD", "KHR"], "currency");
    preloadTables_(["Products", "AddOns", "Settings"]);
    const products = readTable_("Products");
    const addOns = readTable_("AddOns");
    const settings = getSettings_();
    const items = payload.items.map(function(item, index) {
      return prepareOrderItem_(item, index, currency, products, addOns, idempotencyKey, settings);
    });
    const subtotal = items.reduce(function(sum, item) {
      return sum + item.line_total_minor;
    }, 0);
    if (!Number.isSafeInteger(subtotal)) {
      throw new Error("Order subtotal is out of range.");
    }
    const discount = parseMoneyMinor_(payload.discount || "0", currency);
    const deliveryFee = parseMoneyMinor_(payload.delivery_fee || "0", currency);
    if (discount > subtotal) {
      throw new Error("Discount cannot exceed the item subtotal.");
    }
    const tax = payload.tax === undefined || payload.tax === ""
      ? Math.round((subtotal - discount) * settings.tax_rate_basis_points / 10000)
      : parseMoneyMinor_(payload.tax, currency);
    const total = subtotal - discount + tax + deliveryFee;
    if (!Number.isSafeInteger(total)) {
      throw new Error("Order total is out of range.");
    }
    // New websites send amount_received (+ received_currency): the cash handed over, which may be
    // more than the total (change is given) and in either currency. Older websites and offline
    // actions queued before this change send paid_amount, which keeps the old strict rule.
    let settlement = null;
    let paidAmount = 0;
    if (payload.amount_received !== undefined && payload.amount_received !== null &&
        payload.amount_received !== "") {
      const receivedCurrency = choice_(payload.received_currency || currency, ["USD", "KHR"], "received currency");
      const received = parseMoneyMinor_(payload.amount_received, receivedCurrency);
      if (received > 0) {
        settlement = settleReceived_(received, receivedCurrency, total, currency, settings);
        paidAmount = settlement.applied_minor;
      }
    } else {
      paidAmount = parseMoneyMinor_(payload.paid_amount || "0", currency);
      if (paidAmount > total) {
        throw new Error("Paid amount cannot exceed the order total.");
      }
    }

    const channel = choice_(payload.order_channel || "walk_in", ["walk_in", "grab", "other"], "order channel");
    const expectedFulfillment = channel === "grab" ? "delivery" : channel === "walk_in" ? "pickup" : "";
    const fulfillment = choice_(
      payload.fulfillment_method || expectedFulfillment || "pickup",
      ["pickup", "delivery"],
      "fulfillment method"
    );
    if (expectedFulfillment && fulfillment !== expectedFulfillment) {
      throw new Error(channel + " orders must use " + expectedFulfillment + " fulfillment.");
    }
    const orderType = choice_(
      payload.order_type || "walk_in",
      ["walk_in", "advance", "custom_cake"],
      "order type"
    );
    const now = nowIso_();
    const orderId = idempotencyKey;
    const order = {
      id: orderId,
      order_number: "BP-" + Utilities.formatDate(new Date(), Session.getScriptTimeZone(), "yyyyMMdd") +
        "-" + orderId.replace(/-/g, "").slice(0, 6).toUpperCase(),
      customer_name: optionalText_(payload.customer_name, "customer name", 120),
      customer_phone: optionalText_(payload.customer_phone, "customer phone", 40),
      order_type: orderType,
      order_channel: channel,
      fulfillment_method: fulfillment,
      pickup_at: normalizeDateTime_(payload.pickup_at),
      status: "new",
      currency: currency,
      subtotal_minor: subtotal,
      discount_minor: discount,
      tax_minor: tax,
      total_minor: total,
      notes: optionalText_(payload.notes, "notes", 2000),
      custom_details_json: serializeCustomDetails_(payload.custom_details || {}),
      created_at: now,
      updated_at: now,
      location: optionalText_(payload.location, "location", 300),
      delivery_fee_minor: deliveryFee,
      exchange_rate_khr_per_usd: exchangeRate_(settings)
    };

    validateLinkedStock_(items);
    const history = [{
      id: orderId + "_initial_status",
      order_id: orderId,
      status: "new",
      changed_at: now
    }];
    const payments = [];
    if (paidAmount > 0) {
      const method = choice_(payload.payment_method || "cash", ["cash", "qr", "card_terminal", "other"], "payment method");
      payments.push(paymentRecord_(orderId + "_payment_initial", orderId, paidAmount, currency,
        method, now, settlement));
    }
    appendRows_("Orders", [order]);
    appendRows_("OrderItems", items);
    appendRows_("OrderStatusHistory", history);
    appendRows_("Payments", payments);
    reserveLinkedStock_(items, orderId, currency, now);
    const result = finishOrder_(copyRecord_(order), items.map(copyRecord_), payments.map(copyRecord_), history);
    if (settlement) result.last_settlement = settlement;
    return result;
  }, actor);
}

function updateOrderStatus(orderId, status, requestId, sessionToken) {
  const actor = requirePageAccess_(sessionToken, "orders");
  return runIdempotent_(requestId, "updateOrderStatus", function(idempotencyKey) {
    const order = findById_("Orders", requiredText_(orderId, "order id", 80));
    if (!order) {
      throw new Error("Order not found.");
    }
    const nextStatus = choice_(status, ORDER_STATUSES, "status");
    if (nextStatus === order.status) {
      return getOrder_(orderId, order);
    }
    if (STATUS_TRANSITIONS[order.status].indexOf(nextStatus) === -1) {
      throw new Error("An order cannot move from " + order.status + " to " + nextStatus + ".");
    }
    const now = nowIso_();
    order.status = nextStatus;
    order.updated_at = now;
    upsertRows_("Orders", [order]);
    appendRows_("OrderStatusHistory", [{
      id: idempotencyKey + "_status",
      order_id: orderId,
      status: nextStatus,
      changed_at: now
    }]);
    if (nextStatus === "cancelled") {
      releaseLinkedStock_(orderId, now);
    }
    return getOrder_(orderId, copyRecord_(order));
  }, actor);
}

function recordPayment(orderId, payload, requestId, sessionToken) {
  const actor = requirePageAccess_(sessionToken, "orders");
  return runIdempotent_(requestId, "recordPayment", function(idempotencyKey) {
    const order = findById_("Orders", orderId);
    if (!order || order.status === "cancelled") {
      throw new Error("This order cannot receive a payment.");
    }
    // payload.currency is the currency the customer paid in; it may differ from the order's.
    // payload.amount may exceed the balance: the extra is returned as change.
    const receivedCurrency = choice_(payload.currency || order.currency, ["USD", "KHR"], "currency");
    const current = getOrder_(orderId, order);
    if (current.balance_due_minor <= 0) {
      throw new Error("This order is already fully paid.");
    }
    const received = parseMoneyMinor_(payload.amount, receivedCurrency);
    if (received <= 0) {
      throw new Error("Payment must be greater than zero.");
    }
    const settlement = settleReceived_(received, receivedCurrency, current.balance_due_minor,
      order.currency, getSettings_());
    if (settlement.applied_minor <= 0) {
      throw new Error("The amount received is too small to record in " + order.currency + ".");
    }
    const now = nowIso_();
    const payment = paymentRecord_(idempotencyKey + "_payment", orderId, settlement.applied_minor,
      order.currency, choice_(payload.method || "cash", ["cash", "card_terminal", "other"], "payment method"),
      now, settlement);
    appendRows_("Payments", [payment]);
    const result = finishOrder_(current, current.items, current.payments.concat([payment]), current.status_history);
    result.last_settlement = settlement;
    return result;
  }, actor);
}

// A Payments row. amount/currency are what counts toward the order; settlement (optional) adds
// what the customer handed over and the change given.
function paymentRecord_(id, orderId, amountMinor, currency, method, now, settlement) {
  return {
    id: id,
    order_id: orderId,
    amount_minor: amountMinor,
    currency: currency,
    method: method,
    status: "completed",
    paid_at: now,
    created_at: now,
    received_amount_minor: settlement ? settlement.received_minor : amountMinor,
    received_currency: settlement ? settlement.received_currency : currency,
    exchange_rate_khr_per_usd: settlement ? settlement.exchange_rate_khr_per_usd : "",
    change_minor: settlement ? settlement.change_minor : 0
  };
}

function prepareOrderItem_(item, index, currency, products, addOns, orderId, settings) {
  if (!item || typeof item !== "object") {
    throw new Error("Each order item must be an object.");
  }
  const quantity = Number(item.quantity);
  if (!Number.isInteger(quantity) || quantity < 1 || quantity > 10000) {
    throw new Error("Item quantity must be a whole number between 1 and 10000.");
  }
  const itemType = choice_(item.item_type || "custom", ["product", "add_on", "custom"], "item type");
  let catalogId = "";
  let inventoryItemId = "";
  let name = "";
  let skuSnapshot = "";
  let costHistoryId = "";
  let unitCostUsdMinor = "";
  let unitPrice = 0;
  let variant = optionalText_(item.variant, "variant", 80);
  if (itemType === "product" || itemType === "add_on") {
    catalogId = requiredText_(item.catalog_item_id, "catalog item", 80);
    const collection = itemType === "product" ? products : addOns;
    const catalogItem = collection.find(function(record) {
      return record.id === catalogId && isActive_(record);
    });
    if (!catalogItem) {
      throw new Error("The selected catalog item is unavailable.");
    }
    // KHR prices come from the USD price × the Settings exchange rate (see Currency.gs).
    const storedPrice = currency === "USD"
      ? catalogItem.price_usd_minor
      : catalogKhrPriceMinor_(catalogItem, settings || getSettings_());
    if (storedPrice === "" || storedPrice === null || storedPrice === undefined) {
      throw new Error("The selected item has no " + currency + " price.");
    }
    unitPrice = Number(storedPrice);
    if (!Number.isSafeInteger(unitPrice) || unitPrice < 0) {
      throw new Error("The selected item has no " + currency + " price.");
    }
    name = catalogItem.name;
    skuSnapshot = catalogItem.sku || "";
    if (itemType === "product" && catalogItem.size) {
      variant = optionalText_(catalogItem.size, "size", 80);
    }
    inventoryItemId = catalogItem.inventory_item_id || "";
    if (itemType === "product") {
      const costSnapshot = latestProductCostSnapshot_(catalogId);
      if (costSnapshot) {
        const rawUnitCost = costSnapshot.total_unit_cost_usd_minor;
        if (rawUnitCost === "" || rawUnitCost === null || rawUnitCost === undefined) {
          throw new Error("The saved unit cost for " + name + " is invalid.");
        }
        const parsedUnitCost = Number(rawUnitCost);
        if (!Number.isSafeInteger(parsedUnitCost) || parsedUnitCost < 0) {
          throw new Error("The saved unit cost for " + name + " is invalid.");
        }
        costHistoryId = String(costSnapshot.id || "");
        unitCostUsdMinor = parsedUnitCost;
      }
    }
  } else {
    name = requiredText_(item.name, "item name", 160);
    unitPrice = parseMoneyMinor_(item.unit_price, currency);
  }
  if (!Number.isSafeInteger(unitPrice * quantity)) {
    throw new Error("Order line total is out of range.");
  }
  const hasUnitCost = unitCostUsdMinor !== "";
  const lineCostUsdMinor = hasUnitCost ? unitCostUsdMinor * quantity : "";
  if (hasUnitCost && !Number.isSafeInteger(lineCostUsdMinor)) {
    throw new Error("Order line cost total is out of range.");
  }
  return {
    id: orderId + "_item_" + (index + 1),
    order_id: orderId,
    item_type: itemType,
    catalog_item_id: catalogId,
    name_snapshot: name,
    sku_snapshot: skuSnapshot,
    inventory_item_id: inventoryItemId,
    variant: variant,
    quantity: quantity,
    unit_price_minor: unitPrice,
    line_total_minor: unitPrice * quantity,
    cost_history_id: costHistoryId,
    unit_cost_usd_minor: unitCostUsdMinor,
    line_cost_usd_minor: lineCostUsdMinor
  };
}

function latestProductCostSnapshot_(productId) {
  const today = shopDateString_(new Date());
  return readTable_("ProductCostHistory").filter(function(row) {
    return String(row.product_id || "") === String(productId) &&
      String(row.effective_from || "") <= today;
  }).sort(function(a, b) {
    return String(b.effective_from || "").localeCompare(String(a.effective_from || "")) ||
      String(b.created_at || "").localeCompare(String(a.created_at || ""));
  })[0] || null;
}

function validateLinkedStock_(items) {
  const requiredByItem = {};
  const nameByItem = {};
  items.forEach(function(item) {
    if (item.inventory_item_id) {
      requiredByItem[item.inventory_item_id] =
        (requiredByItem[item.inventory_item_id] || 0) + Number(item.quantity) * 1000;
      nameByItem[item.inventory_item_id] = item.name_snapshot;
    }
  });
  Object.keys(requiredByItem).forEach(function(itemId) {
    if (getStockBalanceMilli_(itemId) < requiredByItem[itemId]) {
      throw new Error("Not enough stock for " + nameByItem[itemId] + ".");
    }
  });
}

function reserveLinkedStock_(items, orderId, currency, occurredAt) {
  addStockMovements_(items.filter(function(item) {
    return item.inventory_item_id;
  }).map(function(item) {
    return {
      id: orderId + "_stock_" + item.id,
      inventory_item_id: item.inventory_item_id,
      movement_type: "sale_reserved",
      quantity_delta_milli: -Number(item.quantity) * 1000,
      unit_cost_minor: 0,
      currency: currency,
      reference_id: orderId,
      occurred_at: occurredAt,
      notes: "Reserved for " + orderId
    };
  }));
}

function releaseLinkedStock_(orderId, occurredAt) {
  const original = findRowsByColumn_("StockMovements", "reference_id", orderId).filter(function(movement) {
    return movement.movement_type === "sale_reserved";
  });
  addStockMovements_(original.map(function(movement) {
    return {
      id: orderId + "_release_" + movement.id,
      inventory_item_id: movement.inventory_item_id,
      movement_type: "sale_released",
      quantity_delta_milli: Math.abs(Number(movement.quantity_delta_milli)),
      unit_cost_minor: movement.unit_cost_minor,
      currency: movement.currency,
      reference_id: orderId,
      occurred_at: occurredAt,
      notes: "Released after order cancellation"
    };
  }));
}

// Product / add-on photo: a plain file name kept in web/products/ (letters, numbers, . _ -) or a
// full https:// link. Anything else is refused so the page never loads an unexpected address.
function catalogImage_(value) {
  const textValue = optionalText_(value, "image", 500);
  if (!textValue) return "";
  if (/^[A-Za-z0-9][A-Za-z0-9._-]{0,120}\.(png|jpe?g|webp|gif)$/i.test(textValue)) return textValue;
  if (/^https:\/\/[^\s"'<>]+$/i.test(textValue)) return textValue;
  throw new Error("Image must be a file name like chocolate-cake.jpg (in web/products) or an https:// link.");
}

function isActive_(record) {
  return record.active === true || record.active === 1 || record.active === "TRUE";
}

function optionalMoney_(value, currency) {
  if (value === undefined || value === null || value === "") {
    return "";
  }
  return parseMoneyMinor_(value, currency);
}

function choice_(value, allowed, field) {
  if (typeof value !== "string" || allowed.indexOf(value) === -1) {
    throw new Error(field + " must be one of: " + allowed.join(", ") + ".");
  }
  return value;
}

function normalizeDateTime_(value) {
  if (!value) {
    return "";
  }
  const date = new Date(value);
  if (isNaN(date.getTime())) {
    throw new Error("Pickup time must be a valid date and time.");
  }
  return date.toISOString();
}

function serializeCustomDetails_(value) {
  if (!value || typeof value !== "object" || Array.isArray(value)) {
    throw new Error("Custom cake details must be an object.");
  }
  const result = JSON.stringify(value);
  if (result.length > 4000) {
    throw new Error("Custom cake details are too long.");
  }
  return result;
}
