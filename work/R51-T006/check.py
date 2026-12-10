#!/usr/bin/env python3
"""Focused regression & before/after equivalence runner for cartesianProduct.js."""

import argparse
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

const cartesianProduct = require(
  path.join(repoRoot, 'src/algorithms/sets/cartesian-product/cartesianProduct'),
).default;

const payload = JSON.parse(fs.readFileSync(inputsPath, 'utf8'));
const observations = payload.cases.map((tc) => {
  const aCopy = JSON.parse(JSON.stringify(tc.setA));
  const bCopy = JSON.parse(JSON.stringify(tc.setB));
  const actual = cartesianProduct(aCopy, bCopy);
  return {
    id: tc.id,
    actual,
    setA_after: aCopy,
    setB_after: bCopy,
  };
});

process.stdout.write(`${JSON.stringify({ observations }, null, 2)}\n`);
"""


def get_cmd_version(cmd):
    proc = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=False)
    return proc.stdout.strip() or proc.stderr.strip()


def run_jest_suite():
    jest_cmd = ["npm", "test", "--", "--runInBand"]
    proc = subprocess.run(jest_cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=True)
    combined = "\n".join(part for part in (proc.stdout, proc.stderr) if part)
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
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=["before", "after"], default="after")
    args = parser.parse_args()

    inputs_doc = json.loads(INPUTS_PATH.read_text(encoding="utf-8"))
    print("Precondition Source-Line References:")
    for pre in inputs_doc["preconditions"]:
        print(f"  - {pre['rule']} ({pre['source']})")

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
        output_ok = obs["actual"] == tc["expected"]
        immut_ok = obs["setA_after"] == tc["setA"] and obs["setB_after"] == tc["setB"]
        ok = output_ok and immut_ok
        if ok:
            passed += 1
        else:
            failed += 1
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {tc['id']}: actual={obs['actual']} expected={tc['expected']} immutable={immut_ok}")
        case_results.append(
            {
                "id": tc["id"],
                "category": tc["category"],
                "inputs": {"setA": copy.deepcopy(tc["setA"]), "setB": copy.deepcopy(tc["setB"])},
                "expected": tc["expected"],
                "actual": obs["actual"],
                "immutable": immut_ok,
                "passed": ok,
            }
        )

    print(f"\nFocused Summary ({args.phase}): {passed}/{len(case_results)} passed, {failed} failed.")
    if failed != 0:
        sys.exit(1)

    jest_summary = run_jest_suite()
    print(
        f"Jest Summary ({args.phase}): {jest_summary['tests_passed']}/{jest_summary['tests_total']} "
        f"tests passed ({jest_summary['suites_passed']}/{jest_summary['suites_total']} suites)."
    )

    versions = {
        "python3": get_cmd_version(["python3", "--version"]),
        "node": get_cmd_version(["node", "--version"]),
        "npm": get_cmd_version(["npm", "--version"]),
        "jest": get_cmd_version(["npx", "jest", "--version"]),
        "git_head": get_cmd_version(["git", "rev-parse", "--short", "HEAD"]),
    }

    existing = {}
    if RESULTS_PATH.exists():
        existing = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))

    existing["target"] = inputs_doc["target"]
    existing["function"] = inputs_doc["function"]
    existing["preconditions"] = inputs_doc["preconditions"]
    existing["versions"] = versions
    existing[f"{args.phase}_refactor"] = {
        "total_cases": len(case_results),
        "passed_cases": passed,
        "failed_cases": failed,
        "jest": jest_summary,
        "cases": case_results,
    }

    if "before_refactor" in existing and "after_refactor" in existing:
        before_outputs = [c["actual"] for c in existing["before_refactor"]["cases"]]
        after_outputs = [c["actual"] for c in existing["after_refactor"]["cases"]]
        existing["before_after_match"] = before_outputs == after_outputs
        if not existing["before_after_match"]:
            print("FAIL: Before and after refactor outputs differ!", file=sys.stderr)
            sys.exit(1)

    RESULTS_PATH.write_text(json.dumps(existing, indent=2) + "\n", encoding="utf-8")
    sys.exit(0)


if __name__ == "__main__":
    main()
