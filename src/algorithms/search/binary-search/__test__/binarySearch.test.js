import binarySearch from '../binarySearch';

describe('binarySearch', () => {
  it('should search number in sorted array', () => {
    expect(binarySearch([], 1)).toBe(-1);
    expect(binarySearch([1], 1)).toBe(0);
    expect(binarySearch([1, 2], 1)).toBe(0);
    expect(binarySearch([1, 2], 2)).toBe(1);
    expect(binarySearch([1, 5, 10, 12], 1)).toBe(0);
    expect(binarySearch([1, 5, 10, 12, 14, 17, 22, 100], 17)).toBe(5);
    expect(binarySearch([1, 5, 10, 12, 14, 17, 22, 100], 1)).toBe(0);
    expect(binarySearch([1, 5, 10, 12, 14, 17, 22, 100], 100)).toBe(7);
    expect(binarySearch([1, 5, 10, 12, 14, 17, 22, 100], 0)).toBe(-1);
  });

  it('should search object in sorted array', () => {
    const sortedArrayOfObjects = [
      { key: 1, value: 'value1' },
      { key: 2, value: 'value2' },
      { key: 3, value: 'value3' },
    ];

    const comparator = (a, b) => {
      if (a.key === b.key) return 0;
      return a.key < b.key ? -1 : 1;
    };

    expect(binarySearch([], { key: 1 }, comparator)).toBe(-1);
    expect(binarySearch(sortedArrayOfObjects, { key: 4 }, comparator)).toBe(-1);
    expect(binarySearch(sortedArrayOfObjects, { key: 1 }, comparator)).toBe(0);
    expect(binarySearch(sortedArrayOfObjects, { key: 2 }, comparator)).toBe(1);
    expect(binarySearch(sortedArrayOfObjects, { key: 3 }, comparator)).toBe(2);
  });

  it('should satisfy R51-T003 regression cases without mutating inputs', () => {
    const arr2468 = [2, 4, 6, 8];
    expect(binarySearch(arr2468, 2)).toBe(0);
    expect(binarySearch(arr2468, 8)).toBe(3);
    expect(binarySearch(arr2468, 5)).toBe(-1);
    expect(arr2468).toEqual([2, 4, 6, 8]);

    const singleton = [7];
    expect(binarySearch(singleton, 7)).toBe(0);
    expect(singleton).toEqual([7]);

    const empty = [];
    expect(binarySearch(empty, 7)).toBe(-1);
    expect(empty).toEqual([]);

    const allFives = [5, 5, 5, 5];
    expect(binarySearch(allFives, 5)).toBe(1);
    expect(allFives).toEqual([5, 5, 5, 5]);

    const middleDupes = [1, 2, 2, 2, 3];
    expect(binarySearch(middleDupes, 2)).toBe(2);
    expect(middleDupes).toEqual([1, 2, 2, 2, 3]);
  });
});
