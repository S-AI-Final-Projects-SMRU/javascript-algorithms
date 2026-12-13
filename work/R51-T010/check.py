#!/usr/bin/env python3
"""Focused regression, mutation, and native Jest runner for isPowerOfTwo.js."""

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

WORK_DIR = Path(__file__).resolve().parent
REPO_ROOT = WORK_DIR.parent.parent
TARGET_PATH = REPO_ROOT / "src/algorithms/math/is-power-of-two/isPowerOfTwo.js"
TEST_FILE = "src/algorithms/math/is-power-of-two/__test__/isPowerOfTwo.test.js"
RESULTS_PATH = WORK_DIR / "results.json"

PRECONDITIONS = [
    {
        "rule": "Public signature isPowerOfTwo(number) returning boolean",
        "source": "src/algorithms/math/is-power-of-two/isPowerOfTwo.js:2-5",
    },
    {
        "rule": "Smallest power of two boundary: if (number < 1) return false (2^0 = 1 is smallest valid power of two)",
        "source": "src/algorithms/math/is-power-of-two/isPowerOfTwo.js:6-9",
    },
    {
        "rule": "Repeated division by 2 while dividedNumber !== 1; returns false on non-zero remainder",
        "source": "src/algorithms/math/is-power-of-two/isPowerOfTwo.js:13-22",
    },
    {
        "rule": "Returns true once dividedNumber reaches 1",
        "source": "src/algorithms/math/is-power-of-two/isPowerOfTwo.js:24",
    },
]

NODE_EVAL_SCRIPT = r"""
const fs = require('fs');
const path = require('path');
const Module = require('module');
const babel = require('@babel/core');

const modulePath = path.resolve(process.argv[1]);
const source = fs.readFileSync(modulePath, 'utf8');
const transformed = babel.transformSync(source, {
  filename: modulePath,
  presets: ['@babel/preset-env'],
});
const mod = new Module(modulePath, module);
mod.filename = modulePath;
mod.paths = Module._nodeModulePaths(path.dirname(modulePath));
mod._compile(transformed.code, modulePath);
const isPowerOfTwo = mod.exports.default;

const cases = [
  { name: 'should return true for smallest power of two (1 = 2^0)', input: 1, expected: true },
  { name: 'should return true for ordinary power of two (8 = 2^3)', input: 8, expected: true },
];

const results = cases.map((c) => {
  const actual = isPowerOfTwo(c.input);
  return {
    name: c.name,
    input: c.input,
    expected: c.expected,
    actual,
    passed: actual === c.expected,
  };
});

process.stdout.write(`${JSON.stringify({ results }, null, 2)}\n`);
"""


def get_cmd_version(cmd):
    proc = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=False)
    return proc.stdout.strip() or proc.stderr.strip()


def run_eval(module_path: Path):
    proc = subprocess.run(
        ["node", "-e", NODE_EVAL_SCRIPT, str(module_path)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        print(f"FAIL: Node eval failed for {module_path}: {proc.stderr}", file=sys.stderr)
        sys.exit(1)
    return json.loads(proc.stdout)["results"]


def parse_jest_counts(combined: str):
    suites_match = re.search(
        r"Test Suites:\s*(?:(\d+)\s+failed,\s*)?(\d+)\s+passed,\s*(\d+)\s+total",
        combined,
    )
    tests_match = re.search(
        r"Tests:\s*(?:(\d+)\s+failed,\s*)?(\d+)\s+passed,\s*(\d+)\s+total",
        combined,
    )
    if not suites_match or not tests_match:
        raise RuntimeError("Could not parse Jest test counts from output")
    return {
        "suites_failed": int(suites_match.group(1) or 0),
        "suites_passed": int(suites_match.group(2)),
        "suites_total": int(suites_match.group(3)),
        "tests_failed": int(tests_match.group(1) or 0),
        "tests_passed": int(tests_match.group(2)),
        "tests_total": int(tests_match.group(3)),
    }


def main():
    print("Precondition Source-Line References:")
    for pre in PRECONDITIONS:
        print(f"  - {pre['rule']} ({pre['source']})")

    install_cmd = ["npm", "ci"]
    print(f"\nRunning clean install: {' '.join(install_cmd)}")
    install_proc = subprocess.run(install_cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=False)
    if install_proc.returncode != 0:
        print(f"FAIL: npm ci exited with {install_proc.returncode}", file=sys.stderr)
        print(install_proc.stdout, file=sys.stderr)
        print(install_proc.stderr, file=sys.stderr)
        sys.exit(install_proc.returncode)

    # 1. Focused Jest test run on isPowerOfTwo.test.js
    focused_jest_cmd = ["npx", "jest", TEST_FILE, "--runInBand"]
    print(f"Running focused Jest tests: {' '.join(focused_jest_cmd)}")
    fj_proc = subprocess.run(focused_jest_cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=False)
    fj_combined = "\n".join(p for p in (fj_proc.stdout, fj_proc.stderr) if p)
    if fj_proc.returncode != 0:
        print(f"FAIL: Focused Jest exited with {fj_proc.returncode}", file=sys.stderr)
        print(fj_combined, file=sys.stderr)
        sys.exit(fj_proc.returncode)
    fj_counts = parse_jest_counts(fj_combined)
    print(
        f"[PASS] Focused Jest: {fj_counts['tests_passed']}/{fj_counts['tests_total']} passed "
        f"({fj_counts['tests_failed']} failed)"
    )

    # 2. Original vs Mutant verification (temporary copy in /tmp)
    orig_source = TARGET_PATH.read_text(encoding="utf-8")
    if "if (number < 1)" not in orig_source:
        print("FAIL: Expected 'if (number < 1)' in isPowerOfTwo.js", file=sys.stderr)
        sys.exit(1)

    orig_results = run_eval(TARGET_PATH)
    for r in orig_results:
        status = "PASS" if r["passed"] else "FAIL"
        print(f"[{status}] original | {r['name']}: input={r['input']} expected={r['expected']} actual={r['actual']}")
        if not r["passed"]:
            sys.exit(1)

    mutant_source = orig_source.replace("if (number < 1)", "if (number <= 1)", 1)
    with tempfile.NamedTemporaryFile(
        "w", suffix=".js", prefix="isPowerOfTwo_mutant_", delete=False, encoding="utf-8"
    ) as tf:
        tf.write(mutant_source)
        mutant_path = Path(tf.name)

    try:
        mutant_results = run_eval(mutant_path)
    finally:
        mutant_path.unlink(missing_ok=True)

    failed_assertion_name = None
    mutant_detected = False
    ordinary_still_passed = False
    for r in mutant_results:
        status = "PASS" if r["passed"] else "FAIL (detected)"
        print(f"[{status}] mutant   | {r['name']}: input={r['input']} expected={r['expected']} actual={r['actual']}")
        if r["input"] == 1 and not r["passed"]:
            mutant_detected = True
            failed_assertion_name = r["name"]
        if r["input"] == 8 and r["passed"]:
            ordinary_still_passed = True

    if not mutant_detected or not ordinary_still_passed:
        print(
            f"FAIL: Mutation check did not behave as expected "
            f"(mutant_detected={mutant_detected}, ordinary_still_passed={ordinary_still_passed})",
            file=sys.stderr,
        )
        sys.exit(1)

    # Verify production source was never mutated
    assert TARGET_PATH.read_text(encoding="utf-8") == orig_source, "Production source was modified!"

    # 3. Native repository Jest suite
    native_jest_cmd = ["npm", "test", "--", "--runInBand"]
    print(f"\nRunning native Jest suite: {' '.join(native_jest_cmd)}")
    nj_proc = subprocess.run(native_jest_cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=False)
    nj_combined = "\n".join(p for p in (nj_proc.stdout, nj_proc.stderr) if p)
    if nj_proc.returncode != 0:
        print(f"FAIL: Native Jest exited with {nj_proc.returncode}", file=sys.stderr)
        print(nj_combined, file=sys.stderr)
        sys.exit(nj_proc.returncode)
    nj_counts = parse_jest_counts(nj_combined)
    print(
        f"[PASS] Native Jest: {nj_counts['tests_passed']}/{nj_counts['tests_total']} passed "
        f"({nj_counts['suites_passed']}/{nj_counts['suites_total']} suites, "
        f"{nj_counts['tests_failed']} failed)"
    )

    versions = {
        "python3": get_cmd_version(["python3", "--version"]),
        "node": get_cmd_version(["node", "--version"]),
        "npm": get_cmd_version(["npm", "--version"]),
        "jest": get_cmd_version(["npx", "jest", "--version"]),
        "eslint": get_cmd_version(["npx", "eslint", "--version"]),
    }

    RESULTS_PATH.write_text(
        json.dumps(
            {
                "target": str(TARGET_PATH.relative_to(REPO_ROOT)),
                "test_file": TEST_FILE,
                "install_command": " ".join(install_cmd),
                "preconditions": PRECONDITIONS,
                "versions": versions,
                "focused_jest": {
                    "command": " ".join(focused_jest_cmd),
                    "returncode": fj_proc.returncode,
                    **fj_counts,
                },
                "original_results": orig_results,
                "mutant_results": {
                    "mutation": "if (number < 1) -> if (number <= 1)",
                    "detected": mutant_detected,
                    "failed_assertion_name": failed_assertion_name,
                    "ordinary_input_8_passed": ordinary_still_passed,
                    "cases": mutant_results,
                },
                "native_jest": {
                    "command": " ".join(native_jest_cmd),
                    "returncode": nj_proc.returncode,
                    **nj_counts,
                },
                "all_passed": (
                    fj_counts["tests_failed"] == 0
                    and nj_counts["tests_failed"] == 0
                    and all(r["passed"] for r in orig_results)
                    and mutant_detected
                    and ordinary_still_passed
                ),
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    sys.exit(0)


if __name__ == "__main__":
    main()
