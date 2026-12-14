#!/usr/bin/env python3
"""Correctness and scaling verification runner for buildZArray in zAlgorithm.js."""

import json
import random
import re
import statistics
import subprocess
import sys
from pathlib import Path

WORK_DIR = Path(__file__).resolve().parent
REPO_ROOT = WORK_DIR.parent.parent
FIXTURES_PATH = WORK_DIR / "fixtures.json"
RESULTS_PATH = WORK_DIR / "results.json"

NODE_RUNNER_SCRIPT = r"""
const fs = require('fs');
const path = require('path');
const Module = require('module');
const babel = require('@babel/core');

const repoRoot = process.argv[1];
const targetPath = path.join(repoRoot, 'src/algorithms/string/z-algorithm/zAlgorithm.js');
const payload = JSON.parse(fs.readFileSync(0, 'utf8'));

// Compile zAlgorithm.js in-memory and expose private buildZArray ONLY for this test harness
// without modifying the source file or public API on disk.
const source = fs.readFileSync(targetPath, 'utf8');
const instrumented = `${source}\nexport { buildZArray as __test_buildZArray };\n`;
const transformed = babel.transformSync(instrumented, {
  filename: targetPath,
  presets: ['@babel/preset-env'],
});
const mod = new Module(targetPath, module);
mod.filename = targetPath;
mod.paths = Module._nodeModulePaths(path.dirname(targetPath));
mod._compile(transformed.code, targetPath);

const zAlgorithm = mod.exports.default;
const buildZArray = mod.exports.__test_buildZArray;

// Separate in-memory instrumented copy to count exact character comparisons in buildZArray
// outside the timed benchmark interval (leaving production code and timings untouched).
let __charComparisons = 0;
const __cmpChar = (a, b) => {
  __charComparisons += 1;
  return a === b;
};
const countedSource = instrumented.replace(
  /zString\[zBoxRightIndex - zBoxLeftIndex\] === zString\[zBoxRightIndex\]/g,
  '__cmpChar(zString[zBoxRightIndex - zBoxLeftIndex], zString[zBoxRightIndex])'
);
const countedTransformed = babel.transformSync(countedSource, {
  filename: targetPath,
  presets: ['@babel/preset-env'],
});
const countedMod = new Module(targetPath + '.counted', module);
countedMod.filename = targetPath;
countedMod.paths = Module._nodeModulePaths(path.dirname(targetPath));
const countedWrapper = `(function(exports, require, module, __filename, __dirname, __cmpChar) {\n${countedTransformed.code}\n})`;
const countedFn = require('vm').runInThisContext(countedWrapper);
countedFn(countedMod.exports, require, countedMod, targetPath, path.dirname(targetPath), __cmpChar);
const countedBuildZArray = countedMod.exports.__test_buildZArray;

const literalResults = payload.literal_fixtures.map((fx) => {
  const inputCopy = String(fx.input);
  const actual = buildZArray(inputCopy);
  return {
    id: fx.id,
    actual,
    input_unchanged: inputCopy === fx.input,
  };
});

const publicResults = payload.public_wrapper_checks.map((pc) => ({
  id: pc.id,
  actual: zAlgorithm(pc.text, pc.word),
}));

const benchmarkResults = payload.benchmark_inputs.map((bm) => {
  const s = bm.input;
  // Warm up V8 JIT once outside the measured repetitions.
  buildZArray(s);

  const timesMs = [];
  let lastOutput = null;
  for (let rep = 0; rep < bm.repetitions; rep += 1) {
    const t0 = process.hrtime.bigint();
    lastOutput = buildZArray(s);
    const t1 = process.hrtime.bigint();
    timesMs.push(Number(t1 - t0) / 1e6);
  }

  __charComparisons = 0;
  const countedOutput = countedBuildZArray(s);
  const charComparisons = __charComparisons;

  return {
    n: bm.n,
    times_ms: timesMs,
    char_comparisons: charComparisons,
    counted_matches_actual: JSON.stringify(countedOutput) === JSON.stringify(lastOutput),
    actual: lastOutput,
  };
});

process.stdout.write(
  `${JSON.stringify({ literalResults, publicResults, benchmarkResults })}\n`
);
"""


def naive_z_array(s: str):
    """Independent O(n^2) mathematical definition of the Z-array."""
    n = len(s)
    if n == 0:
        return []
    z = [0] * n
    for i in range(1, n):
        lcp = 0
        while i + lcp < n and s[lcp] == s[i + lcp]:
            lcp += 1
        z[i] = lcp
    return z


def get_cmd_version(cmd):
    proc = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=False)
    return proc.stdout.strip() or proc.stderr.strip()


def main():
    fixtures_doc = json.loads(FIXTURES_PATH.read_text(encoding="utf-8"))

    print("Precondition Source-Line References:")
    for pre in fixtures_doc["preconditions"]:
        print(f"  - {pre['rule']} ({pre['source']})")

    install_cmd = ["npm", "ci"]
    print(f"\nRunning clean install: {' '.join(install_cmd)}")
    install_proc = subprocess.run(install_cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=False)
    if install_proc.returncode != 0:
        print(f"FAIL: npm ci exited with {install_proc.returncode}", file=sys.stderr)
        print(install_proc.stdout, file=sys.stderr)
        print(install_proc.stderr, file=sys.stderr)
        sys.exit(install_proc.returncode)

    # Generate deterministic scaling inputs (seed = 51009)
    rng = random.Random(51009)
    benchmark_sizes = [256, 1024, 4096]
    repetitions = 5
    benchmark_inputs = []
    expected_benchmark_z = {}
    for n in benchmark_sizes:
        s = "".join(rng.choice("abc") for _ in range(n))
        benchmark_inputs.append({"n": n, "input": s, "repetitions": repetitions})
        expected_benchmark_z[n] = naive_z_array(s)

    node_payload = {
        "literal_fixtures": fixtures_doc["literal_fixtures"],
        "public_wrapper_checks": fixtures_doc["public_wrapper_checks"],
        "benchmark_inputs": benchmark_inputs,
    }

    node_proc = subprocess.run(
        ["node", "-e", NODE_RUNNER_SCRIPT, str(REPO_ROOT)],
        input=json.dumps(node_payload),
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if node_proc.returncode != 0:
        print(f"FAIL: Node runner exited with {node_proc.returncode}", file=sys.stderr)
        print(node_proc.stderr, file=sys.stderr)
        sys.exit(1)

    node_out = json.loads(node_proc.stdout)

    # Verify literal fixtures (and independent naive_z_array agreement)
    literal_obs = {r["id"]: r for r in node_out["literalResults"]}
    literal_cases = []
    passed = 0
    failed = 0
    for fx in fixtures_doc["literal_fixtures"]:
        obs = literal_obs[fx["id"]]
        ref = naive_z_array(fx["input"])
        ok = (obs["actual"] == fx["expected"]) and (ref == fx["expected"]) and obs["input_unchanged"]
        if ok:
            passed += 1
        else:
            failed += 1
        print(
            f"[{'PASS' if ok else 'FAIL'}] {fx['id']}: "
            f"expected={fx['expected']} actual={obs['actual']} unchanged={obs['input_unchanged']}"
        )
        literal_cases.append(
            {
                "id": fx["id"],
                "category": fx["category"],
                "input": fx["input"],
                "expected": fx["expected"],
                "independent_reference": ref,
                "actual": obs["actual"],
                "input_unchanged": obs["input_unchanged"],
                "passed": ok,
            }
        )

    # Verify public wrapper checks
    pub_obs = {r["id"]: r for r in node_out["publicResults"]}
    public_cases = []
    for pc in fixtures_doc["public_wrapper_checks"]:
        obs = pub_obs[pc["id"]]
        ok = obs["actual"] == pc["expected"]
        if ok:
            passed += 1
        else:
            failed += 1
        print(f"[{'PASS' if ok else 'FAIL'}] {pc['id']}: expected={pc['expected']} actual={obs['actual']}")
        public_cases.append(
            {
                "id": pc["id"],
                "text": pc["text"],
                "word": pc["word"],
                "expected": pc["expected"],
                "actual": obs["actual"],
                "passed": ok,
            }
        )

    # Verify benchmark correctness & record scaling stats (no timing threshold)
    benchmark_summary = []
    for bm in node_out["benchmarkResults"]:
        n = bm["n"]
        ok = (bm["actual"] == expected_benchmark_z[n]) and bm["counted_matches_actual"]
        if ok:
            passed += 1
        else:
            failed += 1
        times = bm["times_ms"]
        med = statistics.median(times)
        mn = min(times)
        mx = max(times)
        cmp_count = bm["char_comparisons"]
        print(
            f"[{'PASS' if ok else 'FAIL'}] benchmark n={n}: "
            f"correctness={ok}, reps={repetitions}, char_comparisons={cmp_count}, "
            f"median={med:.4f}ms, min={mn:.4f}ms, max={mx:.4f}ms"
        )
        benchmark_summary.append(
            {
                "n": n,
                "repetitions": repetitions,
                "correctness_passed": ok,
                "char_comparisons": cmp_count,
                "times_ms": [round(t, 6) for t in times],
                "median_ms": round(med, 6),
                "min_ms": round(mn, 6),
                "max_ms": round(mx, 6),
            }
        )

    print(f"\nCorrectness & Benchmark Verification Summary: {passed}/{passed + failed} passed, {failed} failed.")
    if failed != 0:
        sys.exit(1)

    jest_cmd = ["npm", "test", "--", "--runInBand"]
    print(f"Running native test suite: {' '.join(jest_cmd)}")
    jest_proc = subprocess.run(jest_cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=False)
    if jest_proc.returncode != 0:
        print(f"FAIL: Jest exited with {jest_proc.returncode}", file=sys.stderr)
        print(jest_proc.stdout, file=sys.stderr)
        print(jest_proc.stderr, file=sys.stderr)
        sys.exit(jest_proc.returncode)

    combined = "\n".join(part for part in (jest_proc.stdout, jest_proc.stderr) if part)
    suites_match = re.search(
        r"Test Suites:\s*(?:(\d+)\s+failed,\s*)?(\d+)\s+passed,\s*(\d+)\s+total",
        combined,
    )
    tests_match = re.search(
        r"Tests:\s*(?:(\d+)\s+failed,\s*)?(\d+)\s+passed,\s*(\d+)\s+total",
        combined,
    )
    if not suites_match or not tests_match:
        print("FAIL: Could not parse Jest test counts from output", file=sys.stderr)
        sys.exit(1)

    jest_summary = {
        "command": " ".join(jest_cmd),
        "returncode": jest_proc.returncode,
        "suites_failed": int(suites_match.group(1) or 0),
        "suites_passed": int(suites_match.group(2)),
        "suites_total": int(suites_match.group(3)),
        "tests_failed": int(tests_match.group(1) or 0),
        "tests_passed": int(tests_match.group(2)),
        "tests_total": int(tests_match.group(3)),
    }
    print(
        f"Native Jest Summary: {jest_summary['tests_passed']}/{jest_summary['tests_total']} tests passed "
        f"({jest_summary['suites_passed']}/{jest_summary['suites_total']} suites, "
        f"{jest_summary['tests_failed']} failed)."
    )

    versions = {
        "python3": get_cmd_version(["python3", "--version"]),
        "node": get_cmd_version(["node", "--version"]),
        "npm": get_cmd_version(["npm", "--version"]),
        "jest": get_cmd_version(["npx", "jest", "--version"]),
        "eslint": get_cmd_version(["npx", "eslint", "--version"]),
        "git_head": get_cmd_version(["git", "rev-parse", "--short", "HEAD"]),
    }

    RESULTS_PATH.write_text(
        json.dumps(
            {
                "target": fixtures_doc["target"],
                "function": fixtures_doc["function"],
                "install_command": " ".join(install_cmd),
                "preconditions": fixtures_doc["preconditions"],
                "versions": versions,
                "literal_cases": literal_cases,
                "public_cases": public_cases,
                "benchmarks": benchmark_summary,
                "jest": jest_summary,
                "all_passed": failed == 0 and jest_summary["tests_failed"] == 0,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    sys.exit(0)


if __name__ == "__main__":
    main()
