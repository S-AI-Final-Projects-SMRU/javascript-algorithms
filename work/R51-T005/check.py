#!/usr/bin/env python3
"""Repeatability & isolation test runner for interpolationSearch.js."""

import json
import re
import subprocess
import sys
from pathlib import Path

WORK_DIR = Path(__file__).resolve().parent
REPO_ROOT = WORK_DIR.parent.parent
INPUTS_PATH = WORK_DIR / "inputs.json"
RESULTS_PATH = WORK_DIR / "results.json"
VERSIONS_PATH = WORK_DIR / "tool-versions.txt"

NODE_RUNNER_SCRIPT = r"""
const fs = require('fs');
const path = require('path');
const Module = require('module');
const babel = require('@babel/core');

const repoRoot = process.argv[1];
const inputsPath = process.argv[2];
const srcPrefix = path.join(repoRoot, 'src') + path.sep;

const originalJsLoader = Module._extensions['.js'];
Module._extensions['.js'] = function compileSrcEsm(mod, filename) {
  if (filename.startsWith(srcPrefix)) {
    const source = fs.readFileSync(filename, 'utf8');
    const transformed = babel.transformSync(source, {
      filename,
      presets: ['@babel/preset-env'],
    });
    return mod._compile(transformed.code, filename);
  }
  return originalJsLoader(mod, filename);
};

const interpolationSearch = require(
  path.join(repoRoot, 'src/algorithms/search/interpolation-search/interpolationSearch'),
).default;

const payload = JSON.parse(fs.readFileSync(inputsPath, 'utf8'));
const iv = payload.intervening_search;

const observations = payload.cases.map((tc) => {
  // Fresh isolated input arrays for call 1, intervening call, and call 2.
  const arr1 = JSON.parse(JSON.stringify(tc.array));
  const ivArr = JSON.parse(JSON.stringify(iv.array));
  const arr2 = JSON.parse(JSON.stringify(tc.array));

  const call1 = interpolationSearch(arr1, tc.seek);
  const interveningActual = interpolationSearch(ivArr, iv.seek);
  const call2 = interpolationSearch(arr2, tc.seek);

  return {
    id: tc.id,
    call_1: call1,
    intervening_actual: interveningActual,
    call_2: call2,
    arr1_after: arr1,
    iv_arr_after: ivArr,
    arr2_after: arr2,
  };
});

process.stdout.write(`${JSON.stringify({ observations }, null, 2)}\n`);
"""


def get_cmd_version(cmd):
    proc = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=False)
    return proc.stdout.strip() or proc.stderr.strip()


def run_jest_suite():
    jest_cmd = [
        "npx",
        "jest",
        "src/algorithms/search/interpolation-search/__test__/interpolationSearch.test.js",
        "--runInBand",
    ]
    proc = subprocess.run(jest_cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=False)
    combined = "\n".join(part for part in (proc.stdout, proc.stderr) if part)
    if proc.returncode != 0:
        print(f"FAIL: Focused Jest command exited with {proc.returncode}", file=sys.stderr)
        print(combined, file=sys.stderr)
        sys.exit(proc.returncode)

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
        "command": " ".join(jest_cmd),
        "returncode": proc.returncode,
        "suites_failed": int(suites_match.group(1) or 0),
        "suites_passed": int(suites_match.group(2)),
        "suites_total": int(suites_match.group(3)),
        "tests_failed": int(tests_match.group(1) or 0),
        "tests_passed": int(tests_match.group(2)),
        "tests_total": int(tests_match.group(3)),
        "new_jest_tests": int(tests_match.group(3)) - 1,
        "output": combined.strip(),
    }


def main():
    inputs_doc = json.loads(INPUTS_PATH.read_text(encoding="utf-8"))
    iv_expected = inputs_doc["intervening_search"]["expected"]
    iv_array = inputs_doc["intervening_search"]["array"]

    node_proc = subprocess.run(
        ["node", "-e", NODE_RUNNER_SCRIPT, str(REPO_ROOT), str(INPUTS_PATH)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if node_proc.returncode != 0:
        print(f"FAIL: Node runner exited with {node_proc.returncode}", file=sys.stderr)
        print(node_proc.stderr, file=sys.stderr)
        sys.exit(1)

    observations = {
        obs["id"]: obs for obs in json.loads(node_proc.stdout)["observations"]
    }

    case_results = []
    passed = 0
    failed = 0

    for tc in inputs_doc["cases"]:
        obs = observations[tc["id"]]
        expected = tc["expected"]

        call1_ok = obs["call_1"] == expected
        call2_ok = obs["call_2"] == expected
        repeatable_ok = obs["call_1"] == obs["call_2"]
        intervening_ok = obs["intervening_actual"] == iv_expected
        immut_ok = (
            obs["arr1_after"] == tc["array"]
            and obs["arr2_after"] == tc["array"]
            and obs["iv_arr_after"] == iv_array
        )

        ok = call1_ok and call2_ok and repeatable_ok and intervening_ok and immut_ok
        if ok:
            passed += 1
        else:
            failed += 1

        status = "PASS" if ok else "FAIL"
        print(
            f"[{status}] {tc['id']}: expected={expected}, "
            f"call1={obs['call_1']}, call2={obs['call_2']}, "
            f"intervening={obs['intervening_actual']}, immutable={immut_ok}"
        )

        case_results.append(
            {
                "id": tc["id"],
                "category": tc["category"],
                "inputs": {"array": tc["array"], "seek": tc["seek"]},
                "expected": expected,
                "actual": {
                    "call_1": obs["call_1"],
                    "intervening": obs["intervening_actual"],
                    "call_2": obs["call_2"],
                },
                "checks": {
                    "call1_ok": call1_ok,
                    "call2_ok": call2_ok,
                    "repeatable_ok": repeatable_ok,
                    "intervening_ok": intervening_ok,
                    "immutable_ok": immut_ok,
                },
                "passed": ok,
            }
        )

    print(f"\nFocused Repeatability Summary: {passed}/{len(case_results)} passed, {failed} failed.")
    if failed != 0:
        sys.exit(1)

    jest_summary = run_jest_suite()
    print(jest_summary["output"])
    print(
        f"Focused Jest Summary: {jest_summary['tests_passed']}/{jest_summary['tests_total']} tests passed "
        f"({jest_summary['new_jest_tests']} new R51-T005 Jest tests, "
        f"{jest_summary['suites_passed']}/{jest_summary['suites_total']} suite, "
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
                "target": inputs_doc["target"],
                "function": inputs_doc["function"],
                "versions": versions,
                "total_cases": len(case_results),
                "passed_cases": passed,
                "failed_cases": failed,
                "all_passed": failed == 0 and jest_summary["tests_failed"] == 0,
                "jest": jest_summary,
                "cases": case_results,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    VERSIONS_PATH.write_text(
        "\n".join(f"{k}: {v}" for k, v in versions.items()) + "\n",
        encoding="utf-8",
    )
    sys.exit(0)


if __name__ == "__main__":
    main()
