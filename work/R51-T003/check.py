#!/usr/bin/env python3
"""Independent regression test runner for src/algorithms/search/binary-search/binarySearch.js."""

import copy
import json
import re
import subprocess
import sys
from pathlib import Path

WORK_DIR = Path(__file__).resolve().parent
REPO_ROOT = WORK_DIR.parent.parent
INPUTS_PATH = WORK_DIR / "inputs.json"
RESULTS_PATH = WORK_DIR / "results.json"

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

const binarySearch = require(
  path.join(repoRoot, 'src/algorithms/search/binary-search/binarySearch'),
).default;

const comparators = {
  default: undefined,
  object_key: (a, b) => {
    if (a.key === b.key) return 0;
    return a.key < b.key ? -1 : 1;
  },
};

const payload = JSON.parse(fs.readFileSync(inputsPath, 'utf8'));
const observations = payload.cases.map((tc) => {
  const arrCopy = JSON.parse(JSON.stringify(tc.array));
  const seekCopy = JSON.parse(JSON.stringify(tc.seek));
  const cmp = comparators[tc.comparator];

  let actualIndex = null;
  let threw = false;
  let error = null;

  try {
    actualIndex = binarySearch(arrCopy, seekCopy, cmp);
  } catch (err) {
    threw = true;
    error = err.message;
  }

  return {
    id: tc.id,
    actual_index: actualIndex,
    threw,
    error,
    array_after: arrCopy,
  };
});

process.stdout.write(`${JSON.stringify({ observations }, null, 2)}\n`);
"""


def linear_search_reference(arr, seek, comparator_name):
    """Independent linear-search reference returning all valid indices or [-1]."""
    matches = []
    for idx, item in enumerate(arr):
        if comparator_name == "object_key":
            if item["key"] == seek["key"]:
                matches.append(idx)
        else:
            if item == seek:
                matches.append(idx)
    return matches if matches else [-1]


def get_cmd_version(cmd):
    """Run a version command and return stripped stdout."""
    proc = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=False)
    return proc.stdout.strip() or proc.stderr.strip()


def main():
    with INPUTS_PATH.open("r", encoding="utf-8") as f:
        inputs_doc = json.load(f)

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
    passed_count = 0
    failed_count = 0

    for tc in inputs_doc["cases"]:
        cid = tc["id"]
        obs = observations[cid]
        ref_valid_indices = linear_search_reference(
            tc["array"], tc["seek"], tc["comparator"]
        )
        expected_valid_indices = tc["expected_valid_indices"]
        expected_array_after = copy.deepcopy(tc["array"])

        ref_matches_expected = ref_valid_indices == expected_valid_indices
        index_ok = (not obs["threw"]) and (obs["actual_index"] in expected_valid_indices)
        no_mutation = obs["array_after"] == expected_array_after
        passed = ref_matches_expected and index_ok and no_mutation

        if passed:
            passed_count += 1
        else:
            failed_count += 1

        status_label = "PASS" if passed else "FAIL"
        print(
            f"[{status_label}] {cid}: actual={obs['actual_index']}, "
            f"expected_in={expected_valid_indices}, ref={ref_valid_indices}, "
            f"mutated={not no_mutation}"
        )

        case_results.append(
            {
                "id": cid,
                "category": tc["category"],
                "inputs": {
                    "array": tc["array"],
                    "seek": tc["seek"],
                    "comparator": tc["comparator"],
                },
                "expected": {
                    "valid_indices": expected_valid_indices,
                    "reference_linear_indices": ref_valid_indices,
                    "array_after": expected_array_after,
                },
                "actual": {
                    "index": obs["actual_index"],
                    "threw": obs["threw"],
                    "error": obs["error"],
                    "array_after": obs["array_after"],
                },
                "checks": {
                    "reference_matches_expected": ref_matches_expected,
                    "index_valid": index_ok,
                    "non_mutating": no_mutation,
                },
                "passed": passed,
            }
        )

    jest_cmd = ["npm", "test", "--", "--runInBand"]
    print(f"\nRunning repository Jest suite: {' '.join(jest_cmd)}")
    try:
        jest_proc = subprocess.run(
            jest_cmd,
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
    except subprocess.CalledProcessError as exc:
        print(f"FAIL: Jest exited with {exc.returncode}", file=sys.stderr)
        if exc.stdout:
            print(exc.stdout, file=sys.stderr)
        if exc.stderr:
            print(exc.stderr, file=sys.stderr)
        sys.exit(exc.returncode or 1)

    jest_combined_output = "\n".join(
        part for part in (jest_proc.stdout, jest_proc.stderr) if part
    )
    suites_match = re.search(
        r"Test Suites:\s*(?:(\d+)\s+failed,\s*)?(\d+)\s+passed,\s*(\d+)\s+total",
        jest_combined_output,
    )
    tests_match = re.search(
        r"Tests:\s*(?:(\d+)\s+failed,\s*)?(\d+)\s+passed,\s*(\d+)\s+total",
        jest_combined_output,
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
        "summary_lines": [
            line
            for line in jest_combined_output.splitlines()
            if line.startswith(("Test Suites:", "Tests:", "Snapshots:", "Time:", "Ran all test suites"))
        ],
    }

    dirty_proc = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    versions = {
        "python3": get_cmd_version(["python3", "--version"]),
        "node": get_cmd_version(["node", "--version"]),
        "npm": get_cmd_version(["npm", "--version"]),
        "jest": get_cmd_version(["npx", "jest", "--version"]),
        "git_head": get_cmd_version(["git", "rev-parse", "--short", "HEAD"]),
        "working_tree_dirty": bool(dirty_proc.stdout.strip()),
    }

    results_doc = {
        "target": inputs_doc["target"],
        "function": inputs_doc["function"],
        "versions": versions,
        "total_cases": len(case_results),
        "passed_cases": passed_count,
        "failed_cases": failed_count,
        "all_passed": failed_count == 0 and jest_summary["tests_failed"] == 0,
        "jest": jest_summary,
        "cases": case_results,
    }

    with RESULTS_PATH.open("w", encoding="utf-8") as f:
        json.dump(results_doc, f, indent=2)
        f.write("\n")

    print(
        f"\nPython Oracle Summary: {passed_count}/{len(case_results)} passed, "
        f"{failed_count} failed."
    )
    print(
        f"Jest Summary: {jest_summary['tests_passed']}/{jest_summary['tests_total']} tests passed "
        f"({jest_summary['suites_passed']}/{jest_summary['suites_total']} suites)."
    )
    sys.exit(0 if failed_count == 0 and jest_summary["tests_failed"] == 0 else 1)


if __name__ == "__main__":
    main()
