# R51-T004 Verification Summary (`kNN`)

- **Target**: `src/algorithms/ml/knn/kNN.js` (`kNN` at line `16`)
- **Branch**: `R51-T004`
- **Tested Revision**: `80cb005` (`working_tree_dirty: true`, base `HEAD` with uncommitted `R51-T004` reviewer fixes)
- **Overall Status**: **PASS**

## Tool Versions

- `python3`: `Python 3.14.7`
- `node`: `v26.9.0`
- `npm`: `11.19.1`
- `jest`: `30.1.3`
- `eslint`: `v8.57.1`
- `git_head`: `80cb005`
- `working_tree_dirty`: `true`

## Inspected Contract & Source Line References

1. **Public signature & parameters** (`src/algorithms/ml/knn/kNN.js:16-21`):
   `export default function kNN(dataSet, labels, toClassify, k = 3)`
2. **Input validation**:
   - `src/algorithms/ml/knn/kNN.js:22-24`: throws `'Either dataSet or labels or toClassify were not set'` when `dataSet`, `labels`, or `toClassify` is falsy.
   - `src/algorithms/ml/knn/kNN.js:31` -> `src/algorithms/math/euclidean-distance/euclideanDistance.js:16` -> `src/algorithms/math/matrix/Matrix.js:61-77` (`validateSameShape`): throws `'Matrices have different shapes'` when `dataSet[i]` and `toClassify` have different feature lengths.
3. **Distance calculation & rounding** (`src/algorithms/math/euclidean-distance/euclideanDistance.js:18-25`):
   Sums `(aCellValue - bCellValue) ** 2` across all dimensions and returns `Number(Math.sqrt(squaresTotal).toFixed(2))` (rounded to 2 decimal places).
4. **Sorting & neighbour selection** (`src/algorithms/ml/knn/kNN.js:38-43`):
   Sorts `distances` ascending (`a.dist < b.dist ? -1 : 1`, returning `0` on equality, preserving original `dataSet` order on equal rounded distances) and takes `.slice(0, k)`.
5. **Majority-class selection & tie behavior** (`src/algorithms/ml/knn/kNN.js:46-59`):
   Counts labels in `kNearest` and updates `topClass` strictly when `labelsCounter[kNearest[i].label] > topClassCount` (`kNN.js:55`). On a tie, the first class in `kNearest` to reach the tied maximum count wins.
6. **Return type & immutability** (`src/algorithms/ml/knn/kNN.js:47,57,62`):
   Returns a single `number` (`topClass`). Does not mutate `dataSet`, `labels`, or `toClassify`.
7. **External dependencies**:
   - `euclideanDistance` imported at `src/algorithms/ml/knn/kNN.js:11` from `src/algorithms/math/euclidean-distance/euclideanDistance.js`.
   - `Matrix` (`* as mtrx`) imported at `src/algorithms/math/euclidean-distance/euclideanDistance.js:5` from `src/algorithms/math/matrix/Matrix.js`.

## Generator Domain Validity

The fixed-seed property-based generator (`seed = 51004`, 120 cases) produces strictly valid inputs:
- **Non-falsy required arguments** (`kNN.js:22-24`): `dataSet`, `labels`, and `toClassify` are always non-empty arrays.
- **Non-empty dataset & 1 label per point** (`kNN.js:29-34`): `n` is drawn from `[1, 12]` and `labels.length === dataSet.length === n`.
- **Matching feature dimensions** (`kNN.js:31`, `euclideanDistance.js:16`, `Matrix.js:61-77`): every point `dataSet[i]` and query `toClassify` has identical dimension `dims` drawn from `[1, 4]`.
- **Valid numeric inputs** (`euclideanDistance.js:20-25`): all feature coordinates are finite numbers in `[-5.0, 5.0]` (`randInt(-10, 10) / 2`), and labels are integers in `[1, 4]`.
- **Valid `k` bounds** (`kNN.js:38-43`): `k` is drawn as an integer in `1 <= k <= n`, ensuring `distances.slice(0, k)` selects `k` valid neighbors.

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
| Automated Runner (Focused + Jest + Mutations) | `python3 work/R51-T004/check.py` | `0` | `Focused Checks: 122/122`; `Jest: 589/589 tests (178/178 suites)`; `4/4` mutations detected |
| Native Jest Suite (via `check.py`) | `npm test -- --runInBand` | `0` | `Test Suites: 178 passed, 178 total`, `Tests: 589 passed, 589 total` |
| ESLint | `npm run lint` | `0` | `0` errors, `0` warnings |

## Mutation Testing (Reproducible Temporary Copies via `check.py`)

`python3 work/R51-T004/check.py` automatically creates temporary broken copies in `/tmp`, runs `python3 work/R51-T004/check.py --target <tmp_copy> --no-jest --no-mutations --no-write` on each, verifies non-zero exit codes, and deletes the temporary files:

| Mutation | Deliberate Change | Exit Code | Result |
| --- | --- | --- | --- |
| `mut1_wrong_class` | `return topClass + 1;` | `1` | `Executed: 122, Passed: 0, Failed: 122` |
| `mut2_mutate_dataset` | `dataSet[0][0] += 1;` before return | `1` | `Executed: 122, Passed: 0, Failed: 122` |
| `mut3_sort_descending` | `return a.dist > b.dist ? -1 : 1;` | `1` | `Executed: 122, Passed: 57, Failed: 65` |
| `mut4_wrong_output_type` | `return [topClass];` | `1` | `Executed: 122, Passed: 0, Failed: 122` |

## Conclusions

- `src/algorithms/ml/knn/kNN.js` satisfies all 2 literal fixtures and all 120 deterministic property-based cases (`122/122` in `check.py`, plus `589/589` in Jest) with zero input mutations, deterministic outputs, and exact adherence to `euclideanDistance`'s 2-decimal rounding and strict `>` tie-breaking.
- No implementation changes to `kNN.js` were needed.
