/**
 * Calculates the Hamming distance between two equal-length strings.
 *
 * Supported domain & boundary contract:
 * - Smallest supported input: `('', '')` (length 0), which returns `0`.
 * - Valid inputs: equal-length strings `a` and `b` (pure, non-mutating).
 * - Unsupported boundary: throws `Error('Strings must be of the same length')`
 *   whenever `a.length !== b.length`.
 *
 * @param {string} a
 * @param {string} b
 * @return {number}
 * @throws {Error} When `a.length !== b.length`.
 */
export default function hammingDistance(a, b) {
  if (a.length !== b.length) {
    throw new Error('Strings must be of the same length');
  }

  let distance = 0;

  for (let i = 0; i < a.length; i += 1) {
    if (a[i] !== b[i]) {
      distance += 1;
    }
  }

  return distance;
}
