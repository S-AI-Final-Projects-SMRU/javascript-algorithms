# R51-T005 Verification Summary (`interpolationSearch`)

- **Target**: `src/algorithms/search/interpolation-search/interpolationSearch.js` (`interpolationSearch`)
- **Branch**: `R51-T005` (`85293e3`)
- **Overall Status**: **PASS**

## Tool Versions

- `python3`: `Python 3.14.7`
- `node`: `v26.9.0`
- `npm`: `11.19.1`
- `jest`: `30.1.3`
- `eslint`: `v8.57.1`
- `git_head`: `85293e3`

## Source Inspection & Purity / Dependency Analysis

- **Public Signature** (`interpolationSearch.js:8`): `export default function interpolationSearch(sortedArray, seekElement)`
- **Return Values & Miss Sentinel**:
  - Returns a `0`-based index (`number`) when found (`interpolationSearch.js:30, 38`).
  - Returns `-1` when missing (`interpolationSearch.js:21, 30, 51`), including for empty arrays `[]` (`leftIndex = 0 > rightIndex = -1`).
- **Duplicate-Index Behavior**:
  - When `rangeDelta === 0` (e.g., `[5, 5, 5, 5]` searching for `5`), line `30` returns `leftIndex` (`0`).
  - When `rangeDelta > 0` (e.g., `[1, 2, 2, 2, 3]` searching for `2`), line `34` computes `middleIndex = 2` and line `38` returns `2`.
  - It returns the first matching index encountered (`leftIndex` or `middleIndex`), not guaranteeing the first occurrence.
- **Mutation Behavior & Purity**:
  - `interpolationSearch` is **pure**: it only reads `sortedArray.length` and `sortedArray[...]` (`lines 10, 13, 15, 30, 37, 42`), mutates only local variables, holds no shared/global state, and does not mutate `sortedArray`.
- **External Dependencies**:
  - **None** (no imports or external modules; uses only standard JavaScript `Math.floor`).

## Commands & Actual Results

| Step | Command | Exit Code | Actual Result |
| --- | --- | --- | --- |
| Clean Install | `npm ci` | `0` | `added 637 packages in 2s` |
| Focused Repeatability + Jest Runner | `python3 work/R51-T005/check.py` | `0` | `9/9` repeatability cases passed (`0` failed); `587/587` Jest tests passed (`178/178` suites, `0` failed) |
| Native Jest Suite (via `check.py`) | `npm test -- --runInBand` | `0` | `Test Suites: 178 passed, 178 total`, `Tests: 587 passed, 587 total` |

## Repeatability & Isolation Results (`9/9` Passed)

Each case ran `call_1 = interpolationSearch(arr1, seek)`, an intervening valid search `interpolationSearch([10, 20, 30, 40, 50], 40) === 3`, and `call_2 = interpolationSearch(arr2, seek)` in the same Node.js process using fresh isolated arrays:

| Case ID | Category | Inputs `(array, seek)` | Expected | `call_1` | Intervening | `call_2` | Immutable | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `req_2468_first_2` | required fixture (first) | `([2, 4, 6, 8], 2)` | `0` | `0` | `3` | `0` | `True` | **PASS** |
| `req_2468_last_8` | required fixture (last) | `([2, 4, 6, 8], 8)` | `3` | `3` | `3` | `3` | `True` | **PASS** |
| `req_2468_missing_5` | required fixture (missing) | `([2, 4, 6, 8], 5)` | `-1` | `-1` | `3` | `-1` | `True` | **PASS** |
| `singleton_found` | singleton (found) | `([7], 7)` | `0` | `0` | `3` | `0` | `True` | **PASS** |
| `singleton_missing` | singleton (missing) | `([7], 3)` | `-1` | `-1` | `3` | `-1` | `True` | **PASS** |
| `empty_array` | empty array | `([], 7)` | `-1` | `-1` | `3` | `-1` | `True` | **PASS** |
| `duplicates_all_equal` | duplicates (`rangeDelta == 0`) | `([5, 5, 5, 5], 5)` | `0` | `0` | `3` | `0` | `True` | **PASS** |
| `duplicates_middle_run` | duplicates (interpolated) | `([1, 2, 2, 2, 3], 2)` | `2` | `2` | `3` | `2` | `True` | **PASS** |
| `duplicates_non_uniform` | duplicates (non-uniform) | `([1, 6, ..., 300], 24)` | `10` | `10` | `3` | `10` | `True` | **PASS** |
