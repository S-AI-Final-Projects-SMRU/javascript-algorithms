import cartesianProduct from '../cartesianProduct';

describe('cartesianProduct', () => {
  it('should return null if there is not enough info for calculation', () => {
    const product1 = cartesianProduct([1], null);
    const product2 = cartesianProduct([], null);

    expect(product1).toBeNull();
    expect(product2).toBeNull();
  });

  it('should calculate the product of two sets', () => {
    const product1 = cartesianProduct([1], [1]);
    const product2 = cartesianProduct([1, 2], [3, 5]);

    expect(product1).toEqual([[1, 1]]);
    expect(product2).toEqual([[1, 3], [1, 5], [2, 3], [2, 5]]);
  });

  it('should satisfy R51-T006 regression fixtures without mutating inputs', () => {
    // Precondition source-line references:
    // - Falsy/empty setA or setB returns null: cartesianProduct.js:10-12
    // - Row-major pair generation without mutating inputs: cartesianProduct.js:15-26

    // Test 1: Smallest valid input.
    const setA1 = [1];
    const setB1 = [2];
    const expected1 = [[1, 2]];
    expect(cartesianProduct(setA1, setB1)).toEqual(expected1);
    expect(setA1).toEqual([1]);
    expect(setB1).toEqual([2]);

    // Test 2: Ordinary input.
    const setA2 = [1, 2];
    const setB2 = [3, 4];
    const expected2 = [
      [1, 3],
      [1, 4],
      [2, 3],
      [2, 4],
    ];
    expect(cartesianProduct(setA2, setB2)).toEqual(expected2);
    expect(setA2).toEqual([1, 2]);
    expect(setB2).toEqual([3, 4]);

    // Precondition boundaries (cartesianProduct.js:10-12).
    expect(cartesianProduct([], [1])).toBeNull();
    expect(cartesianProduct([1], [])).toBeNull();
    expect(cartesianProduct(null, [1])).toBeNull();
  });
});
