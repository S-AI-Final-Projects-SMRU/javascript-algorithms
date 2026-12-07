import kNN from '../kNN';

describe('kNN', () => {
  it('should throw an error on invalid data', () => {
    expect(() => {
      kNN();
    }).toThrow('Either dataSet or labels or toClassify were not set');
  });

  it('should throw an error on invalid labels', () => {
    const noLabels = () => {
      kNN([[1, 1]]);
    };
    expect(noLabels).toThrow('Either dataSet or labels or toClassify were not set');
  });

  it('should throw an error on not giving classification vector', () => {
    const noClassification = () => {
      kNN([[1, 1]], [1]);
    };
    expect(noClassification).toThrow('Either dataSet or labels or toClassify were not set');
  });

  it('should throw an error on not giving classification vector', () => {
    const inconsistent = () => {
      kNN([[1, 1]], [1], [1]);
    };
    expect(inconsistent).toThrow('Matrices have different shapes');
  });

  it('should find the nearest neighbour', () => {
    let dataSet;
    let labels;
    let toClassify;
    let expectedClass;

    dataSet = [[1, 1], [2, 2]];
    labels = [1, 2];
    toClassify = [1, 1];
    expectedClass = 1;
    expect(kNN(dataSet, labels, toClassify)).toBe(expectedClass);

    dataSet = [[1, 1], [6, 2], [3, 3], [4, 5], [9, 2], [2, 4], [8, 7]];
    labels = [1, 2, 1, 2, 1, 2, 1];
    toClassify = [1.25, 1.25];
    expectedClass = 1;
    expect(kNN(dataSet, labels, toClassify)).toBe(expectedClass);

    dataSet = [[1, 1], [6, 2], [3, 3], [4, 5], [9, 2], [2, 4], [8, 7]];
    labels = [1, 2, 1, 2, 1, 2, 1];
    toClassify = [1.25, 1.25];
    expectedClass = 2;
    expect(kNN(dataSet, labels, toClassify, 5)).toBe(expectedClass);
  });

  it('should find the nearest neighbour with equal distances', () => {
    const dataSet = [[0, 0], [1, 1], [0, 2]];
    const labels = [1, 3, 3];
    const toClassify = [0, 1];
    const expectedClass = 3;
    expect(kNN(dataSet, labels, toClassify)).toBe(expectedClass);
  });

  it('should find the nearest neighbour in 3D space', () => {
    const dataSet = [[0, 0, 0], [0, 1, 1], [0, 0, 2]];
    const labels = [1, 3, 3];
    const toClassify = [0, 0, 1];
    const expectedClass = 3;
    expect(kNN(dataSet, labels, toClassify)).toBe(expectedClass);
  });

  it('should satisfy literal regression fixtures without mutating inputs', () => {
    // Precondition source-line references:
    // - Non-falsy dataSet, labels, toClassify: src/algorithms/ml/knn/kNN.js:22-24
    // - Matching feature dimensions: src/algorithms/ml/knn/kNN.js:31 ->
    //   src/algorithms/math/euclidean-distance/euclideanDistance.js:16 ->
    //   src/algorithms/math/matrix/Matrix.js:61-77 (validateSameShape)
    // - Valid 1 <= k <= dataSet.length & 1 label/point: src/algorithms/ml/knn/kNN.js:29-43
    //
    // Fixture A: Smallest valid input.
    const dataSetA = [[0]];
    const labelsA = [7];
    const toClassifyA = [0];
    const kA = 1;
    const expectedA = 7;

    expect(kNN(dataSetA, labelsA, toClassifyA, kA)).toBe(expectedA);
    expect(dataSetA).toEqual([[0]]);
    expect(labelsA).toEqual([7]);
    expect(toClassifyA).toEqual([0]);

    // Fixture B: Ordinary input.
    // Distances to [1, 0] rounded to 2 decimals:
    // [0, 0] -> 1 (label 1), [2, 0] -> 1 (label 1),
    // [0, 2] -> 2.24 (label 2), [5, 5] -> 6.4 (label 2).
    // Top 3 neighbors have labels [1, 1, 2]; majority class is 1.
    const dataSetB = [
      [0, 0],
      [2, 0],
      [0, 2],
      [5, 5],
    ];
    const labelsB = [1, 1, 2, 2];
    const toClassifyB = [1, 0];
    const kB = 3;
    const expectedB = 1;

    expect(kNN(dataSetB, labelsB, toClassifyB, kB)).toBe(expectedB);
    expect(dataSetB).toEqual([
      [0, 0],
      [2, 0],
      [0, 2],
      [5, 5],
    ]);
    expect(labelsB).toEqual([1, 1, 2, 2]);
    expect(toClassifyB).toEqual([1, 0]);
  });

  it('should satisfy property-based invariants across 120 deterministic seeded cases', () => {
    // Generator constraints and establishing source lines:
    // - Non-falsy dataSet, labels, toClassify: src/algorithms/ml/knn/kNN.js:22-24
    // - Non-empty dataSet & 1 label per point: src/algorithms/ml/knn/kNN.js:29-34
    // - Matching feature dimensions (validateSameShape): src/algorithms/ml/knn/kNN.js:31 ->
    //   src/algorithms/math/euclidean-distance/euclideanDistance.js:16 ->
    //   src/algorithms/math/matrix/Matrix.js:61-77
    // - Numeric features & 2-decimal rounding: euclideanDistance.js:20-25
    // - Valid integer 1 <= k <= dataSet.length: src/algorithms/ml/knn/kNN.js:38-43
    // - Strict '>' majority-vote & scalar return: src/algorithms/ml/knn/kNN.js:46-62
    const createRng = (initialSeed) => {
      let state = initialSeed;
      return () => {
        state = (state * 1664525 + 1013904223) % 4294967296;
        return state / 4294967296;
      };
    };

    const randInt = (rng, min, max) => min + Math.floor(rng() * (max - min + 1));

    const independentKnnReference = (dataSet, labels, toClassify, k) => {
      const distances = dataSet.map((point, idx) => {
        let sumSq = 0;
        for (let d = 0; d < point.length; d += 1) {
          sumSq += (point[d] - toClassify[d]) ** 2;
        }
        return {
          dist: Number(Math.sqrt(sumSq).toFixed(2)),
          label: labels[idx],
        };
      });

      const kNearest = distances
        .sort((a, b) => {
          if (a.dist === b.dist) return 0;
          return a.dist < b.dist ? -1 : 1;
        })
        .slice(0, k);

      const counts = {};
      let topClass = 0;
      let topCount = 0;
      for (let i = 0; i < kNearest.length; i += 1) {
        const currentLabel = kNearest[i].label;
        counts[currentLabel] = (counts[currentLabel] || 0) + 1;
        if (counts[currentLabel] > topCount) {
          topCount = counts[currentLabel];
          topClass = currentLabel;
        }
      }
      return topClass;
    };

    const rng = createRng(51004);
    const totalCases = 120;

    for (let caseIndex = 0; caseIndex < totalCases; caseIndex += 1) {
      const n = randInt(rng, 1, 12);
      const dims = randInt(rng, 1, 4);
      const k = randInt(rng, 1, n);

      const dataSet = [];
      const labels = [];
      for (let i = 0; i < n; i += 1) {
        const point = [];
        for (let d = 0; d < dims; d += 1) {
          point.push(randInt(rng, -10, 10) / 2);
        }
        dataSet.push(point);
        labels.push(randInt(rng, 1, 4));
      }

      const toClassify = [];
      for (let d = 0; d < dims; d += 1) {
        toClassify.push(randInt(rng, -10, 10) / 2);
      }

      const dataSetSnapshot = dataSet.map((row) => [...row]);
      const labelsSnapshot = [...labels];
      const querySnapshot = [...toClassify];

      const expected = independentKnnReference(dataSetSnapshot, labelsSnapshot, querySnapshot, k);
      const actual1 = kNN(dataSet, labels, toClassify, k);
      const actual2 = kNN(
        dataSetSnapshot.map((row) => [...row]),
        [...labelsSnapshot],
        [...querySnapshot],
        k,
      );

      expect(typeof actual1).toBe('number');
      expect(actual1).toBe(expected);
      expect(actual2).toBe(actual1);
      expect(dataSet).toEqual(dataSetSnapshot);
      expect(labels).toEqual(labelsSnapshot);
      expect(toClassify).toEqual(querySnapshot);
    }
  });
});
