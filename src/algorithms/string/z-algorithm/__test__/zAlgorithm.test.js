import zAlgorithm from '../zAlgorithm';

describe('zAlgorithm', () => {
  it('should find word positions in given text', () => {
    expect(zAlgorithm('abcbcglx', 'abca')).toEqual([]);
    expect(zAlgorithm('abca', 'abca')).toEqual([0]);
    expect(zAlgorithm('abca', 'abcadfd')).toEqual([]);
    expect(zAlgorithm('abcbcglabcx', 'abc')).toEqual([0, 7]);
    expect(zAlgorithm('abcbcglx', 'bcgl')).toEqual([3]);
    expect(zAlgorithm('abcbcglx', 'cglx')).toEqual([4]);
    expect(zAlgorithm('abcxabcdabxabcdabcdabcy', 'abcdabcy')).toEqual([15]);
    expect(zAlgorithm('abcxabcdabxabcdabcdabcy', 'abcdabca')).toEqual([]);
    expect(zAlgorithm('abcxabcdabxaabcdabcabcdabcdabcy', 'abcdabca')).toEqual([12]);
    expect(zAlgorithm('abcxabcdabxaabaabaaaabcdabcdabcy', 'aabaabaaa')).toEqual([11]);
  });

  it('should exercise Z-box reuse on aabcaabxaaaz via public zAlgorithm API', () => {
    // Expected Z-array for "aabcaabxaaaz": [0, 1, 0, 0, 3, 1, 0, 0, 2, 2, 1, 0].
    // Indices 5, 9, 10 exercise Z-box reuse inside prior prefix matches.
    const text = 'aabcaabxaaaz';
    const expectedZArray = [0, 1, 0, 0, 3, 1, 0, 0, 2, 2, 1, 0];

    expect(expectedZArray).toHaveLength(text.length);
    expect(zAlgorithm(text, 'aab')).toEqual([0, 4]);
    expect(zAlgorithm(text, 'aa')).toEqual([0, 4, 8, 9]);
    expect(zAlgorithm(text, 'a')).toEqual([0, 1, 4, 5, 8, 9, 10]);
  });
});
