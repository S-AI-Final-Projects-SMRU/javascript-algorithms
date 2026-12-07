# R51-T003 Verification Summary (`binarySearch`)

- **Target**: `src/algorithms/search/binary-search/binarySearch.js` (`binarySearch`)
- **Branch**: `R51-T003`
- **Tested Revision**: `deeb0ff` (base `HEAD` with uncommitted `R51-T003` reviewer fixes in the working tree)
- **Overall Status**: **PASS**

## Tool Versions

- `python3`: `Python 3.14.7`
- `node`: `v26.9.0`
- `npm`: `11.19.1`
- `jest`: `30.1.3`
- `git_head`: `deeb0ff`
- `working_tree_dirty`: `true`

## Commands & Actual Results

| Step | Command | Actual Result | Test Count |
| --- | --- | --- | --- |
| Dependency Install | `npm ci` | Exit code `0` (`added 637 packages in 2s`) | — |
| Focused Python + Jest Runner | `python3 work/R51-T003/check.py` | Exit code `0` (`24/24` Python oracle; `588/588` Jest) | `24` + `588` |
| Repository Jest Suite | `npm test -- --runInBand` | Exit code `0` (`178 passed, 178 total` suites) | `588` |
| ESLint | `npm run lint` | Exit code `0` (`0` errors, `0` warnings) | — |

## Contract & Reference Verification

- **Independent Reference**: `linear_search_reference` in `work/R51-T003/check.py` performs a sequential linear scan without calling `binarySearch` or reproducing binary search.
- **Return Contract**: Returns a matching index when present (`0`-based) and `-1` when missing. For duplicate values, `binarySearch.js` returns the first matching middle index encountered (e.g., `binarySearch([5, 5, 5, 5], 5) === 1`, `binarySearch([1, 2, 2, 2, 3], 2) === 2`), documented in `src/algorithms/search/binary-search/binarySearch.js` and verified in `src/algorithms/search/binary-search/__test__/binarySearch.test.js`.
- **Immutability**: Every Python oracle case and native Jest regression case verifies that the input array is not mutated.
- **Custom Comparator**: Verified `object_key` comparator (`{ key, value }` objects) for both found and missing cases.
- **Algorithm Preservation**: The `binarySearch` algorithm and public interface in `src/algorithms/search/binary-search/binarySearch.js` were not modified.

## Test Cases Summary (`24/24` Passed)

| Case ID | Category | Inputs `(array, seek, comparator)` | Expected Valid Indices | Actual Index | Mutated | Status |
| --- | --- | --- | --- | --- | --- | --- |
| `req_2468_first_2` | required fixture (first element) | `([2, 4, 6, 8], 2, default)` | `[0]` | `0` | `False` | **PASS** |
| `req_2468_last_8` | required fixture (last element) | `([2, 4, 6, 8], 8, default)` | `[3]` | `3` | `False` | **PASS** |
| `req_2468_missing_5` | required fixture (missing element) | `([2, 4, 6, 8], 5, default)` | `[-1]` | `-1` | `False` | **PASS** |
| `empty_array_number` | empty array | `([], 1, default)` | `[-1]` | `-1` | `False` | **PASS** |
| `singleton_found` | singleton array (found) | `([7], 7, default)` | `[0]` | `0` | `False` | **PASS** |
| `singleton_missing_below` | singleton array (missing below) | `([7], 0, default)` | `[-1]` | `-1` | `False` | **PASS** |
| `singleton_missing_above` | singleton array (missing above) | `([7], 9, default)` | `[-1]` | `-1` | `False` | **PASS** |
| `two_elem_first` | two-element array (first) | `([1, 3], 1, default)` | `[0]` | `0` | `False` | **PASS** |
| `two_elem_last` | two-element array (last) | `([1, 3], 3, default)` | `[1]` | `1` | `False` | **PASS** |
| `two_elem_missing_middle` | two-element array (missing between) | `([1, 3], 2, default)` | `[-1]` | `-1` | `False` | **PASS** |
| `odd_length_middle` | middle element (odd length) | `([1, 3, 5, 7, 9], 5, default)` | `[2]` | `2` | `False` | **PASS** |
| `even_length_middle_left` | middle element (even length) | `([10, 20, 30, 40], 20, default)` | `[1]` | `1` | `False` | **PASS** |
| `even_length_middle_right` | middle element (even length) | `([10, 20, 30, 40], 30, default)` | `[2]` | `2` | `False` | **PASS** |
| `missing_below_min` | missing element (below min) | `([10, 20, 30, 40], 5, default)` | `[-1]` | `-1` | `False` | **PASS** |
| `missing_above_max` | missing element (above max) | `([10, 20, 30, 40], 50, default)` | `[-1]` | `-1` | `False` | **PASS** |
| `duplicates_all_equal` | duplicates (all identical) | `([5, 5, 5, 5], 5, default)` | `[0, 1, 2, 3]` | `1` | `False` | **PASS** |
| `duplicates_middle_run` | duplicates (middle run) | `([1, 2, 2, 2, 3], 2, default)` | `[1, 2, 3]` | `2` | `False` | **PASS** |
| `duplicates_start` | duplicates (at start) | `([1, 1, 2, 3], 1, default)` | `[0, 1]` | `1` | `False` | **PASS** |
| `duplicates_end` | duplicates (at end) | `([1, 2, 3, 3], 3, default)` | `[2, 3]` | `2` | `False` | **PASS** |
| `boundary_negative_zero_positive_min` | boundary values (negative min) | `([-10, -5, 0, 5, 10], -10, default)` | `[0]` | `0` | `False` | **PASS** |
| `boundary_zero` | boundary values (zero) | `([-10, -5, 0, 5, 10], 0, default)` | `[2]` | `2` | `False` | **PASS** |
| `strings_middle` | strings (default comparator) | `(["a", "b", "c"], "b", default)` | `[1]` | `1` | `False` | **PASS** |
| `custom_comparator_object_found` | custom comparator (object found) | `([{key:1,value:"v1"},{key:2,value:"v2"},{key:3,value:"v3"}], {key:2}, object_key)` | `[1]` | `1` | `False` | **PASS** |
| `custom_comparator_object_missing` | custom comparator (object missing) | `([{key:1,value:"v1"},{key:2,value:"v2"},{key:3,value:"v3"}], {key:4}, object_key)` | `[-1]` | `-1` | `False` | **PASS** |
