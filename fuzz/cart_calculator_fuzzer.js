const { computeCartTotal } = require("../src/utils/cartMath");

/**
 * CIFuzz / Jazzer.js harness for cart calculation invariants.
 * @param {Buffer} data
 */
module.exports.fuzz = function (data) {
  if (!data || data.length === 0) return;

  let payload;
  try {
    payload = JSON.parse(data.toString("utf8"));
  } catch {
    return;
  }

  if (!payload || !Array.isArray(payload.items)) return;

  const result = computeCartTotal(payload.items, payload.discountPct);

  if (
    typeof result.total !== "number" ||
    Number.isNaN(result.total) ||
    !Number.isFinite(result.total) ||
    result.total < 0
  ) {
    throw new Error(`Invariant violated: invalid total=${result.total}`);
  }

  const hasPositiveQty = payload.items.some((item) => Number(item?.qty) > 0);
  if (!hasPositiveQty && result.canCheckout) {
    throw new Error("Invariant violated: checkout enabled with zero quantity");
  }
};
