# R51-T010 Verification Summary (`isPowerOfTwo`)

- **Target**: `src/algorithms/math/is-power-of-two/isPowerOfTwo.js` (`isPowerOfTwo` at line `5`)
- **Test File**: `src/algorithms/math/is-power-of-two/__test__/isPowerOfTwo.test.js`
- **Overall Status**: **PASS**

## Objective

Prove that a regression test detects the plausible one-line boundary mutation `if (number < 1)` -> `if (number <= 1)` in `isPowerOfTwo.js:7` while preserving the original implementation and public interface.

## Function Contract & Source-Line Preconditions

- **Public Signature** (`isPowerOfTwo.js:2-5`): `export default function isPowerOfTwo(number)` returning `boolean`.
- **Expected Behavior**:
  - `isPowerOfTwo.js:6-9`: `if (number < 1) { return false; }` establishes `1` ($2^0$) as the smallest valid power of two.
  - `isPowerOfTwo.js:13-22`: repeatedly divides `dividedNumber` by `2` while `dividedNumber !== 1`, returning `false` on any non-zero remainder (`lines 15-19`).
  - `isPowerOfTwo.js:24`: returns `true` when `dividedNumber` reaches `1`.
- **Input Mutation & External Dependencies**: Non-mutating (primitive `number` input; only local `dividedNumber` is updated). Zero external dependencies.

## Literal Fixtures & Independent Calculations

| Input | Calculation | Expected | Rationale |
| --- | --- | --- | --- |
| `1` | $2^0 = 1$ | `true` | Smallest power of two; `1 < 1` is `false` (`isPowerOfTwo.js:7`), `while (1 !== 1)` is skipped (`line 14`), returns `true` (`line 24`). |
| `8` | $2^3 = 8$ | `true` | Ordinary power of two; `8 -> 4 -> 2 -> 1` with zero remainders (`lines 14-22`), returns `true` (`line 24`). |

## Mutation Explanation (`if (number < 1)` -> `if (number <= 1)`)

- Changing `<` to `<=` at `isPowerOfTwo.js:7` misclassifies the boundary `number === 1` ($2^0$) as less than or equal to `1` and returns `false` immediately, failing the named boundary assertion `should return true for smallest power of two (1 = 2^0)`.
- For `number === 8`, `8 <= 1` is still `false`, so the mutant still passes `should return true for ordinary power of two (8 = 2^3)`.
- Mutation testing was run only against a temporary copy in `/tmp`, which was deleted immediately afterward; `src/algorithms/math/is-power-of-two/isPowerOfTwo.js` was never modified.

## Original vs. Mutant Results

| Case | Named Assertion | Expected | Original Actual | Mutant Actual |
| --- | --- | --- | --- | --- |
| Input `1` | `should return true for smallest power of two (1 = 2^0)` | `true` | `true` (**PASS**) | `false` (**FAIL — detected**) |
| Input `8` | `should return true for ordinary power of two (8 = 2^3)` | `true` | `true` (**PASS**) | `true` (**PASS**) |

## Test Execution Commands & Tool Versions

- **Tool Versions**: `python3`: `Python 3.14.7`, `node`: `v26.9.0`, `npm`: `11.19.1`, `jest`: `30.1.3`, `eslint`: `v8.57.1`
- **Clean Install**: `npm ci` (exit code `0`)
- **Focused Jest**: `npx jest src/algorithms/math/is-power-of-two/__test__/isPowerOfTwo.test.js --runInBand` -> `3/3` tests passed (`0` failed)
- **Full Runner**: `python3 work/R51-T010/check.py` -> exit code `0`
- **Native Jest Suite**: `npm test -- --runInBand` -> `589/589` tests passed across `178/178` suites (`0` failed)
- **ESLint**: `npm run lint` -> exit code `0` (`0` errors, `0` warnings)

## Final Conclusion

The new regression test `should return true for smallest power of two (1 = 2^0)` reliably detects the `if (number < 1)` -> `if (number <= 1)` boundary mutation while `isPowerOfTwo.js` passes all focused (`3/3`) and native (`589/589`) Jest tests without modification.
