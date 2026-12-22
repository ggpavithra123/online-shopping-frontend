function computeCartTotal(items, discountPct = 0) {
  const safeDiscount = Number.isFinite(discountPct)
    ? Math.min(Math.max(discountPct, 0), 100)
    : 0;

  let subtotal = 0;
  if (Array.isArray(items)) {
    for (const item of items) {
      const price = Number(item?.price);
      const qty = Number(item?.qty);
      if (!Number.isFinite(price) || !Number.isFinite(qty) || price < 0 || qty < 0) {
        continue;
      }
      subtotal += price * qty;
    }
  }

  const total = Number((subtotal * (1 - safeDiscount / 100)).toFixed(2));
  const canCheckout = Array.isArray(items) && items.some((item) => Number(item?.qty) > 0) && total >= 0;
  return { subtotal, total, canCheckout };
}

function parseQueryFilters(rawQuery) {
  if (typeof rawQuery !== "string" || rawQuery.length === 0) {
    return {};
  }
  const params = new URLSearchParams(rawQuery.slice(0, 4096));
  const out = {};
  for (const [key, value] of params.entries()) {
    out[key] = value;
  }
  return out;
}

module.exports = { computeCartTotal, parseQueryFilters };

// CIFuzz dry-run PR verification
