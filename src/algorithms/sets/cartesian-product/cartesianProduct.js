/**
 * Appends all `[elementA, elementB]` pairs for a single element of `setA`.
 * @param {*[]} product
 * @param {*} elementA
 * @param {*[]} setB
 */
function extendCartesianProduct(product, elementA, setB) {
  for (let indexB = 0; indexB < setB.length; indexB += 1) {
    product.push([elementA, setB[indexB]]);
  }
}

/**
 * Generates Cartesian Product of two sets.
 * @param {*[]} setA
 * @param {*[]} setB
 * @return {*[]}
 */
export default function cartesianProduct(setA, setB) {
  // Check if input sets are not empty.
  // Otherwise return null since we can't generate Cartesian Product out of them.
  if (!setA || !setB || !setA.length || !setB.length) {
    return null;
  }

  // Init product set.
  const product = [];

  // Go through all elements of setA and extend the product with pairs from setB.
  for (let indexA = 0; indexA < setA.length; indexA += 1) {
    extendCartesianProduct(product, setA[indexA], setB);
  }

  // Return cartesian product set.
  return product;
}
