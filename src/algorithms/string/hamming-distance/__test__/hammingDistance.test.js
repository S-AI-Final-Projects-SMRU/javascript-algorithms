import hammingDistance from '../hammingDistance';

describe('hammingDistance', () => {
  it('should throw an error when trying to compare the strings of different lengths', () => {
    const compareStringsOfDifferentLength = () => {
      hammingDistance('a', 'aa');
    };

    expect(compareStringsOfDifferentLength).toThrow(
      new Error('Strings must be of the same length'),
    );
    expect(() => hammingDistance('', 'a')).toThrow(
      new Error('Strings must be of the same length'),
    );
    expect(() => hammingDistance('a', '')).toThrow(
      new Error('Strings must be of the same length'),
    );
    expect(() => hammingDistance('GAGCCT', 'CATCG')).toThrow(
      new Error('Strings must be of the same length'),
    );
  });

  it('should calculate difference between two strings', () => {
    expect(hammingDistance('', '')).toBe(0);
    expect(hammingDistance('a', 'a')).toBe(0);
    expect(hammingDistance('a', 'b')).toBe(1);
    expect(hammingDistance('abc', 'add')).toBe(2);
    expect(hammingDistance('abc', 'xyz')).toBe(3);
    expect(hammingDistance('GAGCCT', 'GAGCCT')).toBe(0);
    expect(hammingDistance('GAGCCT', 'CATCGT')).toBe(3);
    expect(hammingDistance('karolin', 'kathrin')).toBe(3);
    expect(hammingDistance('karolin', 'kerstin')).toBe(3);
    expect(hammingDistance('1011101', '1001001')).toBe(2);
    expect(hammingDistance('2173896', '2233796')).toBe(3);
  });
});
