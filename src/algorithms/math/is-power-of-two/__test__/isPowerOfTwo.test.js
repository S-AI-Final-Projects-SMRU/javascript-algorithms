import isPowerOfTwo from '../isPowerOfTwo';

describe('isPowerOfTwo', () => {
  it('should check if the number is made by multiplying twos', () => {
    expect(isPowerOfTwo(-1)).toBe(false);
    expect(isPowerOfTwo(0)).toBe(false);
    expect(isPowerOfTwo(1)).toBe(true);
    expect(isPowerOfTwo(2)).toBe(true);
    expect(isPowerOfTwo(3)).toBe(false);
    expect(isPowerOfTwo(4)).toBe(true);
    expect(isPowerOfTwo(5)).toBe(false);
    expect(isPowerOfTwo(6)).toBe(false);
    expect(isPowerOfTwo(7)).toBe(false);
    expect(isPowerOfTwo(8)).toBe(true);
    expect(isPowerOfTwo(10)).toBe(false);
    expect(isPowerOfTwo(12)).toBe(false);
    expect(isPowerOfTwo(16)).toBe(true);
    expect(isPowerOfTwo(31)).toBe(false);
    expect(isPowerOfTwo(64)).toBe(true);
    expect(isPowerOfTwo(1024)).toBe(true);
    expect(isPowerOfTwo(1023)).toBe(false);
  });

  // Precondition source-line references:
  // - Smallest power of two boundary (if (number < 1) return false): isPowerOfTwo.js:7-9
  // - Repeated division by 2 until 1: isPowerOfTwo.js:13-24
  it('should return true for smallest power of two (1 = 2^0)', () => {
    const input = 1;
    const expected = true;
    expect(isPowerOfTwo(input)).toBe(expected);
  });

  it('should return true for ordinary power of two (8 = 2^3)', () => {
    const input = 8;
    const expected = true;
    expect(isPowerOfTwo(input)).toBe(expected);
  });
});
