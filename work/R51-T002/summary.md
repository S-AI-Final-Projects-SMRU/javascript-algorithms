# R51-T002 Verification Summary (`hammingDistance`)

- Target: `src/algorithms/string/hamming-distance/hammingDistance.js` (`hammingDistance` at line `15`)
- Overall Status: **PASS**
- Focused Jest Command: `npx jest src/algorithms/string/hamming-distance/__test__/hammingDistance.test.js --watchAll=false` (passed: 2/2)
- Native Repo Test Command: `npm test -- --watchAll=false` (passed: 595/595)
- Lint Command: `npm run lint` (exit code: 0)

## Tool Versions

- `node`: `v26.9.0`
- `npm`: `11.19.1`
- `jest`: `30.1.3`
- `eslint`: `v8.57.1`
- `python3`: `Python 3.14.7`
- `git_head`: `c12bda7`

## Boundary Table (Source Contract Citations)

| Fixture ID | Category | Inputs `(a, b)` | Expected | Actual | Source Contract | Status |
| --- | --- | --- | --- | --- | --- | --- |
| `smallest_empty_strings` | valid boundary (smallest supported domain) | `("", "")` | `0` | `0` | `src/algorithms/string/hamming-distance/hammingDistance.js:16-18`; `src/algorithms/string/hamming-distance/hammingDistance.js:20-28` | **PASS** |
| `boundary_single_identical` | valid boundary (length 1, identical) | `("a", "a")` | `0` | `0` | `src/algorithms/string/hamming-distance/hammingDistance.js:16-18`; `src/algorithms/string/hamming-distance/hammingDistance.js:22-28` | **PASS** |
| `boundary_single_differing` | valid boundary (length 1, differing) | `("a", "b")` | `1` | `1` | `src/algorithms/string/hamming-distance/hammingDistance.js:16-18`; `src/algorithms/string/hamming-distance/hammingDistance.js:22-28` | **PASS** |
| `identical_gagcct` | valid interior (identical strings) | `("GAGCCT", "GAGCCT")` | `0` | `0` | `src/algorithms/string/hamming-distance/hammingDistance.js:16-18`; `src/algorithms/string/hamming-distance/hammingDistance.js:22-28` | **PASS** |
| `fixture_gagcct_catcgt` | valid interior (required differing fixture) | `("GAGCCT", "CATCGT")` | `3` | `3` | `src/algorithms/string/hamming-distance/hammingDistance.js:16-18`; `src/algorithms/string/hamming-distance/hammingDistance.js:22-28` | **PASS** |
| `all_differing_abc_xyz` | valid interior (maximum distance == length) | `("abc", "xyz")` | `3` | `3` | `src/algorithms/string/hamming-distance/hammingDistance.js:16-18`; `src/algorithms/string/hamming-distance/hammingDistance.js:22-28` | **PASS** |
| `unsupported_empty_vs_single` | unsupported boundary (length 0 vs 1) | `("", "a")` | Throws `Strings must be of the same length` | Throws `Strings must be of the same length` | `src/algorithms/string/hamming-distance/hammingDistance.js:16-18` | **PASS** |
| `unsupported_single_vs_empty` | unsupported boundary (length 1 vs 0) | `("a", "")` | Throws `Strings must be of the same length` | Throws `Strings must be of the same length` | `src/algorithms/string/hamming-distance/hammingDistance.js:16-18` | **PASS** |
| `unsupported_gagcct_vs_catcg` | unsupported boundary (length 6 vs 5) | `("GAGCCT", "CATCG")` | Throws `Strings must be of the same length` | Throws `Strings must be of the same length` | `src/algorithms/string/hamming-distance/hammingDistance.js:16-18` | **PASS** |
| `unsupported_a_vs_aa` | unsupported interior (length 1 vs 2) | `("a", "aa")` | Throws `Strings must be of the same length` | Throws `Strings must be of the same length` | `src/algorithms/string/hamming-distance/hammingDistance.js:16-18` | **PASS** |

## Undefined / Out-of-Contract Behavior

- Non-string inputs (e.g., null, undefined, numbers, arrays) have no runtime typeof check in hammingDistance.js; no TypeError/RangeError policy is imposed.

## Detailed Fixture Observations

### `smallest_empty_strings` (valid boundary (smallest supported domain)) — PASS
- Inputs: `{"a": "", "b": ""}`
- Preconditions:
  - `src/algorithms/string/hamming-distance/hammingDistance.js:16-18`: a.length !== b.length evaluates 0 !== 0 (false), passing precondition check
  - `src/algorithms/string/hamming-distance/hammingDistance.js:20-28`: for loop terminates immediately (0 < 0 is false) and returns 0
- Return Expected: `{"threw": false, "error": null, "distance": 0}`
- Return Actual:   `{"threw": false, "error": null, "distance": 0}` (match=True)
- Mutation Expected: `{"a_after": "", "b_after": ""}`
- Mutation Actual:   `{"a_after": "", "b_after": ""}` (match=True)

### `boundary_single_identical` (valid boundary (length 1, identical)) — PASS
- Inputs: `{"a": "a", "b": "a"}`
- Preconditions:
  - `src/algorithms/string/hamming-distance/hammingDistance.js:16-18`: a.length !== b.length evaluates 1 !== 1 (false)
  - `src/algorithms/string/hamming-distance/hammingDistance.js:22-28`: a[0] !== b[0] ('a' !== 'a') is false so distance stays 0
- Return Expected: `{"threw": false, "error": null, "distance": 0}`
- Return Actual:   `{"threw": false, "error": null, "distance": 0}` (match=True)
- Mutation Expected: `{"a_after": "a", "b_after": "a"}`
- Mutation Actual:   `{"a_after": "a", "b_after": "a"}` (match=True)

### `boundary_single_differing` (valid boundary (length 1, differing)) — PASS
- Inputs: `{"a": "a", "b": "b"}`
- Preconditions:
  - `src/algorithms/string/hamming-distance/hammingDistance.js:16-18`: a.length !== b.length evaluates 1 !== 1 (false)
  - `src/algorithms/string/hamming-distance/hammingDistance.js:22-28`: a[0] !== b[0] ('a' !== 'b') is true so distance increments to 1
- Return Expected: `{"threw": false, "error": null, "distance": 1}`
- Return Actual:   `{"threw": false, "error": null, "distance": 1}` (match=True)
- Mutation Expected: `{"a_after": "a", "b_after": "b"}`
- Mutation Actual:   `{"a_after": "a", "b_after": "b"}` (match=True)

### `identical_gagcct` (valid interior (identical strings)) — PASS
- Inputs: `{"a": "GAGCCT", "b": "GAGCCT"}`
- Preconditions:
  - `src/algorithms/string/hamming-distance/hammingDistance.js:16-18`: a.length !== b.length evaluates 6 !== 6 (false)
  - `src/algorithms/string/hamming-distance/hammingDistance.js:22-28`: All 6 character positions satisfy a[i] === b[i], returning 0
- Return Expected: `{"threw": false, "error": null, "distance": 0}`
- Return Actual:   `{"threw": false, "error": null, "distance": 0}` (match=True)
- Mutation Expected: `{"a_after": "GAGCCT", "b_after": "GAGCCT"}`
- Mutation Actual:   `{"a_after": "GAGCCT", "b_after": "GAGCCT"}` (match=True)

### `fixture_gagcct_catcgt` (valid interior (required differing fixture)) — PASS
- Inputs: `{"a": "GAGCCT", "b": "CATCGT"}`
- Preconditions:
  - `src/algorithms/string/hamming-distance/hammingDistance.js:16-18`: a.length !== b.length evaluates 6 !== 6 (false)
  - `src/algorithms/string/hamming-distance/hammingDistance.js:22-28`: a[i] !== b[i] holds at i=0 ('G'/'C'), i=2 ('G'/'T'), i=4 ('C'/'G') and fails at i=1,3,5, returning 3
- Return Expected: `{"threw": false, "error": null, "distance": 3}`
- Return Actual:   `{"threw": false, "error": null, "distance": 3}` (match=True)
- Mutation Expected: `{"a_after": "GAGCCT", "b_after": "CATCGT"}`
- Mutation Actual:   `{"a_after": "GAGCCT", "b_after": "CATCGT"}` (match=True)

### `all_differing_abc_xyz` (valid interior (maximum distance == length)) — PASS
- Inputs: `{"a": "abc", "b": "xyz"}`
- Preconditions:
  - `src/algorithms/string/hamming-distance/hammingDistance.js:16-18`: a.length !== b.length evaluates 3 !== 3 (false)
  - `src/algorithms/string/hamming-distance/hammingDistance.js:22-28`: All 3 positions satisfy a[i] !== b[i], returning 3
- Return Expected: `{"threw": false, "error": null, "distance": 3}`
- Return Actual:   `{"threw": false, "error": null, "distance": 3}` (match=True)
- Mutation Expected: `{"a_after": "abc", "b_after": "xyz"}`
- Mutation Actual:   `{"a_after": "abc", "b_after": "xyz"}` (match=True)

### `unsupported_empty_vs_single` (unsupported boundary (length 0 vs 1)) — PASS
- Inputs: `{"a": "", "b": "a"}`
- Preconditions:
  - `src/algorithms/string/hamming-distance/hammingDistance.js:16-18`: a.length !== b.length evaluates 0 !== 1 (true) and throws Error('Strings must be of the same length')
- Return Expected: `{"threw": true, "error": "Strings must be of the same length", "distance": null}`
- Return Actual:   `{"threw": true, "error": "Strings must be of the same length", "distance": null}` (match=True)
- Mutation Expected: `{"a_after": "", "b_after": "a"}`
- Mutation Actual:   `{"a_after": "", "b_after": "a"}` (match=True)

### `unsupported_single_vs_empty` (unsupported boundary (length 1 vs 0)) — PASS
- Inputs: `{"a": "a", "b": ""}`
- Preconditions:
  - `src/algorithms/string/hamming-distance/hammingDistance.js:16-18`: a.length !== b.length evaluates 1 !== 0 (true) and throws Error('Strings must be of the same length')
- Return Expected: `{"threw": true, "error": "Strings must be of the same length", "distance": null}`
- Return Actual:   `{"threw": true, "error": "Strings must be of the same length", "distance": null}` (match=True)
- Mutation Expected: `{"a_after": "a", "b_after": ""}`
- Mutation Actual:   `{"a_after": "a", "b_after": ""}` (match=True)

### `unsupported_gagcct_vs_catcg` (unsupported boundary (length 6 vs 5)) — PASS
- Inputs: `{"a": "GAGCCT", "b": "CATCG"}`
- Preconditions:
  - `src/algorithms/string/hamming-distance/hammingDistance.js:16-18`: a.length !== b.length evaluates 6 !== 5 (true) and throws Error('Strings must be of the same length')
- Return Expected: `{"threw": true, "error": "Strings must be of the same length", "distance": null}`
- Return Actual:   `{"threw": true, "error": "Strings must be of the same length", "distance": null}` (match=True)
- Mutation Expected: `{"a_after": "GAGCCT", "b_after": "CATCG"}`
- Mutation Actual:   `{"a_after": "GAGCCT", "b_after": "CATCG"}` (match=True)

### `unsupported_a_vs_aa` (unsupported interior (length 1 vs 2)) — PASS
- Inputs: `{"a": "a", "b": "aa"}`
- Preconditions:
  - `src/algorithms/string/hamming-distance/hammingDistance.js:16-18`: a.length !== b.length evaluates 1 !== 2 (true) and throws Error('Strings must be of the same length')
- Return Expected: `{"threw": true, "error": "Strings must be of the same length", "distance": null}`
- Return Actual:   `{"threw": true, "error": "Strings must be of the same length", "distance": null}` (match=True)
- Mutation Expected: `{"a_after": "a", "b_after": "aa"}`
- Mutation Actual:   `{"a_after": "a", "b_after": "aa"}` (match=True)
