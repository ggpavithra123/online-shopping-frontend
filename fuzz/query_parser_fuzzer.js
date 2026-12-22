const { parseQueryFilters } = require("../src/utils/cartMath");

/**
 * CIFuzz / Jazzer.js harness for URL query/filter parsing.
 * @param {Buffer} data
 */
module.exports.fuzz = function (data) {
  if (!data || data.length === 0) return;
  const input = data.toString("utf8");
  const parsed = parseQueryFilters(input);
  if (typeof parsed !== "object" || parsed === null) {
    throw new Error("Invariant violated: query parser returned non-object");
  }
};
