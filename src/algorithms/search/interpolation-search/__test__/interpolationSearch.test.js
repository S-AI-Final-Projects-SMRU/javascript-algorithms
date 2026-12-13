import interpolationSearch from '../interpolationSearch';

describe('interpolationSearch', () => {
  it('should search elements in sorted array of numbers', () => {
    expect(interpolationSearch([], 1)).toBe(-1);
    expect(interpolationSearch([1], 1)).toBe(0);
    expect(interpolationSearch([1], 0)).toBe(-1);
    expect(interpolationSearch([1, 1], 1)).toBe(0);
    expect(interpolationSearch([1, 2], 1)).toBe(0);
    expect(interpolationSearch([1, 2], 2)).toBe(1);
    expect(interpolationSearch([10, 20, 30, 40, 50], 40)).toBe(3);
    expect(interpolationSearch([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15], 14)).toBe(13);
    expect(interpolationSearch([1, 6, 7, 8, 12, 13, 14, 19, 21, 23, 24, 24, 24, 300], 24)).toBe(10);
    expect(interpolationSearch([1, 2, 3, 700, 800, 1200, 1300, 1400, 1900], 600)).toBe(-1);
    expect(interpolationSearch([1, 2, 3, 700, 800, 1200, 1300, 1400, 1900], 1)).toBe(0);
    expect(interpolationSearch([1, 2, 3, 700, 800, 1200, 1300, 1400, 1900], 2)).toBe(1);
    expect(interpolationSearch([1, 2, 3, 700, 800, 1200, 1300, 1400, 1900], 3)).toBe(2);
    expect(interpolationSearch([1, 2, 3, 700, 800, 1200, 1300, 1400, 1900], 700)).toBe(3);
    expect(interpolationSearch([1, 2, 3, 700, 800, 1200, 1300, 1400, 1900], 800)).toBe(4);
    expect(interpolationSearch([0, 2, 3, 700, 800, 1200, 1300, 1400, 1900], 1200)).toBe(5);
    expect(interpolationSearch([1, 2, 3, 700, 800, 1200, 1300, 1400, 19000], 800)).toBe(4);
    expect(interpolationSearch([0, 10, 11, 12, 13, 14, 15], 10)).toBe(1);
  });

  it('should handle R51-T005 basic searching cases', () => {
    expect(interpolationSearch([2, 4, 6, 8], 2)).toBe(0);
    expect(interpolationSearch([2, 4, 6, 8], 8)).toBe(3);
    expect(interpolationSearch([2, 4, 6, 8], 5)).toBe(-1);
  });

  it('should handle R51-T005 singleton and empty boundary cases', () => {
    expect(interpolationSearch([7], 7)).toBe(0);
    expect(interpolationSearch([7], 3)).toBe(-1);
    expect(interpolationSearch([], 7)).toBe(-1);
  });

  it('should preserve recorded duplicate-index behavior', () => {
    expect(interpolationSearch([5, 5, 5, 5], 5)).toBe(0);
    expect(interpolationSearch([1, 2, 2, 2, 3], 2)).toBe(2);
    expect(
      interpolationSearch([1, 6, 7, 8, 12, 13, 14, 19, 21, 23, 24, 24, 24, 300], 24),
    ).toBe(10);
  });

  it('should be repeatable and leave input arrays unchanged across calls', () => {
    const firstInput = Object.freeze([2, 4, 6, 8]);
    const interveningInput = Object.freeze([10, 20, 30, 40, 50]);
    const secondInput = Object.freeze([2, 4, 6, 8]);

    expect(interpolationSearch(firstInput, 2)).toBe(0);
    expect(interpolationSearch(interveningInput, 40)).toBe(3);
    expect(interpolationSearch(secondInput, 2)).toBe(0);

    expect(firstInput).toEqual([2, 4, 6, 8]);
    expect(interveningInput).toEqual([10, 20, 30, 40, 50]);
    expect(secondInput).toEqual([2, 4, 6, 8]);

    const dupFirst = Object.freeze([1, 2, 2, 2, 3]);
    const dupSecond = Object.freeze([1, 2, 2, 2, 3]);
    expect(interpolationSearch(dupFirst, 2)).toBe(2);
    expect(interpolationSearch(interveningInput, 40)).toBe(3);
    expect(interpolationSearch(dupSecond, 2)).toBe(2);
    expect(dupFirst).toEqual([1, 2, 2, 2, 3]);
    expect(dupSecond).toEqual([1, 2, 2, 2, 3]);
  });
});
