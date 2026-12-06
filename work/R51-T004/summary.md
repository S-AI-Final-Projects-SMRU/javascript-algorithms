# R51-T004 Verification Summary (`kNN`)

- **Target**: `src/algorithms/ml/knn/kNN.js` (`kNN` at line `13`)
- **Branch**: `R51-T004` (at `85293e3`)
- **Overall Status**: **PASS**

## Tool Versions

- `python3`: `Python 3.14.7`
- `node`: `v26.9.0`
- `npm`: `11.19.1`
- `jest`: `30.1.3`
- `eslint`: `v8.57.1`
- `git_head`: `85293e3`

## Inspected Contract & Source Line References

1. **Public signature & parameters** (`src/algorithms/ml/knn/kNN.js:13-18`):
   `export default function kNN(dataSet, labels, toClassify, k = 3)`
2. **Input validation**:
   - `src/algorithms/ml/knn/kNN.js:19-21`: throws `'Either dataSet or labels or toClassify were not set'` when `dataSet`, `labels`, or `toClassify` is falsy.
   - `src/algorithms/ml/knn/kNN.js:28` -> `src/algorithms/math/euclidean-distance/euclideanDistance.js:16`: calls `mtrx.validateSameShape([dataSet[i]], [toClassify])`, throwing `'Matrices have different shapes'` when feature dimensions differ.
3. **Distance calculation & rounding** (`src/algorithms/math/euclidean-distance/euclideanDistance.js:18-25`):
   Sums `(aCellValue - bCellValue) ** 2` across all dimensions and returns `Number(Math.sqrt(squaresTotal).toFixed(2))` (rounded to 2 decimal places).
4. **Sorting & neighbour selection** (`src/algorithms/ml/knn/kNN.js:35-40`):
   Sorts `distances` ascending (`a.dist < b.dist ? -1 : 1`, returning `0` on equality, preserving original `dataSet` order on equal rounded distances) and takes `.slice(0, k)`.
5. **Majority-class selection & tie behavior** (`src/algorithms/ml/knn/kNN.js:43-56`):
   Counts labels in `kNearest` and updates `topClass` strictly when `labelsCounter[kNearest[i].label] > topClassCount` (`kNN.js:52`). On a tie, the first class in `kNearest` to reach the tied maximum count wins.
6. **Return type & immutability** (`src/algorithms/ml/knn/kNN.js:44,54,59`):
   Returns a single `number` (`topClass`). Does not mutate `dataSet`, `labels`, or `toClassify`.
7. **External dependencies**:
   - `euclideanDistance` imported at `src/algorithms/ml/knn/kNN.js:11` from `src/algorithms/math/euclidean-distance/euclideanDistance.js`.
   - `Matrix` (`* as mtrx`) imported at `src/algorithms/math/euclidean-distance/euclideanDistance.js:5` from `src/algorithms/math/matrix/Matrix.js`.

## Independent Calculations for Literal Fixtures

- **Fixture A (Smallest valid input)**:
  - `dataSet = [[0]]`, `labels = [7]`, `toClassify = [0]`, `k = 1`
  - Distance from `[0]` to `[0]` is `Number(Math.sqrt(0).toFixed(2)) = 0`.
  - `kNearest = [{ dist: 0, label: 7 }]` -> `expected = 7`.
- **Fixture B (Ordinary input)**:
  - `dataSet = [[0, 0], [2, 0], [0, 2], [5, 5]]`, `labels = [1, 1, 2, 2]`, `toClassify = [1, 0]`, `k = 3`
  - Distances to `[1, 0]`:
    - `[0, 0]`: `sqrt((0-1)^2 + (0-0)^2) = 1` -> `1` (label `1`)
    - `[2, 0]`: `sqrt((2-1)^2 + (0-0)^2) = 1` -> `1` (label `1`)
    - `[0, 2]`: `sqrt((0-1)^2 + (2-0)^2) = sqrt(5) = 2.23606...` -> `2.24` (label `2`)
    - `[5, 5]`: `sqrt((5-1)^2 + (5-0)^2) = sqrt(41) = 6.40312...` -> `6.4` (label `2`)
  - Top `k = 3` neighbors: labels `[1, 1, 2]` -> class `1` has count `2`, class `2` has count `1` -> `expected = 1`.
- **Readable small generated case (`pbt_case_000`)**:
  - `dataSet = [[-1.0, 0.5], [1.5, -0.5], [0.0, 2.0]]`, `labels = [2, 1, 2]`, `toClassify = [0.0, 0.5]`, `k = 2`
  - Distances: `[-1.0, 0.5]` -> `1.0` (label `2`), `[1.5, -0.5]` -> `1.8` (label `1`), `[0.0, 2.0]` -> `1.5` (label `2`).
  - Top 2 neighbors: labels `[2, 2]` -> `expected = 2`.

## Verification Commands & Results

| Check | Command | Exit Code | Counts / Output |
| --- | --- | --- | --- |
| Clean Install | `npm ci` | `0` | `added 637 packages in 3s` |
| Focused Python Runner | `python3 work/R51-T004/check.py` | `0` | `Executed: 122, Passed: 122, Failed: 0` (2 literal + 120 seeded PBT) |
| Native Jest Suite | `npm test -- --runInBand` | `0` | `Test Suites: 178 passed, 178 total`, `Tests: 589 passed, 589 total` |
| ESLint | `npm run lint` | `0` | `0` errors, `0` warnings |

## Mutation Testing (Temporary Copies in `/tmp`)

All 4 deliberate regressions were tested against temporary copies via `python3 work/R51-T004/check.py --target <tmp_copy> --no-write`, and all temporary copies were deleted afterward:

| Mutation | Deliberate Change | Exit Code | Result |
| --- | --- | --- | --- |
| `mut1_wrong_class` | `return topClass + 1;` | `1` | `Executed: 122, Passed: 0, Failed: 122` |
| `mut2_mutate_dataset` | `dataSet[0][0] += 1;` before return | `1` | `Executed: 122, Passed: 0, Failed: 122` |
| `mut3_sort_descending` | `return a.dist > b.dist ? -1 : 1;` | `1` | `Executed: 122, Passed: 57, Failed: 65` |
| `mut4_wrong_output_type` | `return [topClass];` | `1` | `Executed: 122, Passed: 0, Failed: 122` |

## Conclusions

- `src/algorithms/ml/knn/kNN.js` satisfies all 2 literal fixtures and all 120 deterministic property-based cases (`122/122` in `check.py`, plus `589/589` in Jest) with zero input mutations, deterministic outputs, and exact adherence to `euclideanDistance`'s 2-decimal rounding and strict `>` tie-breaking.
- No implementation changes to `kNN.js` were needed.
