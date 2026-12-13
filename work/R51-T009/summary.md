# R51-T009 Verification Summary (`buildZArray` in `zAlgorithm.js`)

- **Target**: `src/algorithms/string/z-algorithm/zAlgorithm.js` (`buildZArray` at lines `8–99`; public wrapper `zAlgorithm` at lines `106–132`)
- **Branch**: `R51-T009` (`85293e3`)
- **Overall Status**: **PASS**

## Tool Versions

- `python3`: `Python 3.14.7`
- `node`: `v26.9.0`
- `npm`: `11.19.1`
- `jest`: `30.1.3`
- `eslint`: `v8.57.1`
- `git_head`: `85293e3`

## Function Contract & Source-Line Preconditions

- **Signature & Input**: `buildZArray(zString)` (`zAlgorithm.js:8`) takes a string `zString` (private helper; `zAlgorithm(text, word)` at `zAlgorithm.js:106` is the sole public export).
- **Return Type & Shape**: Returns `number[]` (`zArray`) of length `zString.length` (`zAlgorithm.js:10, 98`), where `zArray[0] === 0` for non-empty strings and `[]` for `""`.
- **Input Mutation & External Dependencies**: Non-mutating (JS strings are immutable; `zArray` is newly allocated). Zero external dependencies.
- **Source-Line Preconditions**:
  - `zAlgorithm.js:8-10, 98`: Allocates `zArray` of length `zString.length` initialized to `0`.
  - `zAlgorithm.js:28, 44, 85`: Iterates `charIndex` from `1` to `zString.length - 1` using string indexing `zString[...]`.
  - `zAlgorithm.js:29-57`: Outside Z-box (`charIndex > zBoxRightIndex`), resets `[zBoxLeftIndex, zBoxRightIndex]` to `charIndex` and expands `zBoxRightIndex` while prefix characters match.
  - `zAlgorithm.js:58-94`: Inside Z-box, computes `zBoxShift = charIndex - zBoxLeftIndex` (`line 63`); reuses `zArray[zBoxShift]` when within the Z-box (`lines 68-71`), otherwise shifts `zBoxLeftIndex = charIndex` (`line 79`) and expands `zBoxRightIndex` (`lines 83-92`).
  - `zAlgorithm.js:2, 106-132`: `zAlgorithm(text, word)` forms `` `${word}$${text}` ``, calls `buildZArray`, and maps matches of length `word.length` back to text positions.
- **Private Function Testing Note**: `buildZArray` is not exported. Rather than modifying `zAlgorithm.js` on disk, `check.py` compiles `zAlgorithm.js` in-memory via Babel to expose `buildZArray` for direct Z-array assertions and benchmarks while also testing the public `zAlgorithm` wrapper.

## Literal & Public Wrapper Correctness (`6/6` Passed)

| Case ID | Input | Expected | Actual | Input Unchanged | Status |
| --- | --- | --- | --- | --- | --- |
| `smallest_non_empty` | `"a"` | `[0]` | `[0]` | `True` | **PASS** |
| `empty_boundary` | `""` | `[]` | `[]` | `True` | **PASS** |
| `ordinary_aabcaabxaaaz` | `"aabcaabxaaaz"` | `[0, 1, 0, 0, 3, 1, 0, 0, 2, 2, 1, 0]` | `[0, 1, 0, 0, 3, 1, 0, 0, 2, 2, 1, 0]` | `True` | **PASS** |
| `public_zAlgorithm_aab` | `("aabcaabxaaaz", "aab")` | `[0, 4]` | `[0, 4]` | — | **PASS** |
| `public_zAlgorithm_single` | `("a", "a")` | `[0]` | `[0]` | — | **PASS** |
| `public_zAlgorithm_empty` | `("", "a")` | `[]` | `[]` | — | **PASS** |

## Scaling Benchmark Methodology & Results (`n = 256, 1024, 4096`)

- **Methodology**: Deterministic strings of length `n` over `'abc'` generated with `random.Random(51009)`. Each size is warmed up once, then timed across `5` repetitions using `process.hrtime.bigint()` around `buildZArray(s)` only—excluding Node.js process startup, Babel compilation, input generation, JSON serialization, and file I/O. Correctness is verified outside the timed interval against an independent $O(n^2)$ `naive_z_array(s)` oracle. No arbitrary timing threshold is used for pass/fail.

| `n` | Reps | Correctness | Repetitions (ms) | Median (ms) | Min (ms) | Max (ms) |
| --- | --- | --- | --- | --- | --- | --- |
| `256` | `5` | `True` | `0.016708, 0.018042, 0.011125, 0.009334, 0.010291` | `0.011125` | `0.009334` | `0.018042` |
| `1024` | `5` | `True` | `0.038667, 0.038875, 0.044834, 0.01275, 0.009792` | `0.038667` | `0.009792` | `0.044834` |
| `4096` | `5` | `True` | `0.04025, 0.036, 0.0355, 0.034375, 0.034416` | `0.0355` | `0.034375` | `0.04025` |

## Complexity Analysis

- **Theoretical Worst-Case Time Complexity**: $O(n)$. Each character `charIndex` is visited once in the outer loop (`zAlgorithm.js:28`). Inside the Z-box, `zArray[zBoxShift]` is reused in $O(1)$ (`lines 68-71`) when it does not reach `zBoxRightIndex`. Whenever character comparisons are performed (`lines 42-48, 83-88`), `zBoxRightIndex` advances strictly rightward and never decreases below `charIndex`, so at most $n$ successful extensions and $n$ mismatches occur across the entire execution.
- **Theoretical Auxiliary Space Complexity**: $O(n)$ for the returned `zArray` of length `n` (`zAlgorithm.js:10`).
- **Theory vs. Observed Timings**: Observed sub-millisecond wall-clock timings (`0.01–0.04 ms`) are subject to V8 JIT tier-up, CPU cache, and OS timer noise and do not by themselves prove asymptotic worst-case complexity; they confirm fast execution and exact correctness across $n \in \{256, 1024, 4096\}$.

## Native Repository Tests

- **Clean Install**: `npm ci` (exit code `0`)
- **Native Test Command**: `npm test -- --runInBand` (exit code `0`)
- **Actual Counts**: `Test Suites: 178 passed, 178 total`, `Tests: 587 passed, 587 total`, `0` failed.
