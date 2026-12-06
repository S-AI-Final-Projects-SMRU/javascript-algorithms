#!/usr/bin/env python3
"""Focused regression & property-based test runner for src/algorithms/ml/knn/kNN.js."""

import argparse
import copy
import json
import math
import random
import subprocess
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

WORK_DIR = Path(__file__).resolve().parent
REPO_ROOT = WORK_DIR.parent.parent
DEFAULT_TARGET = REPO_ROOT / "src/algorithms/ml/knn/kNN.js"
RESULTS_PATH = WORK_DIR / "results.json"
VERSIONS_PATH = WORK_DIR / "versions.txt"

NODE_RUNNER_SCRIPT = r"""
const fs = require('fs');
const path = require('path');
const Module = require('module');
const babel = require('@babel/core');

const repoRoot = process.argv[1];
const targetPath = process.argv[2];
const casesJson = fs.readFileSync(0, 'utf8');
const srcPrefix = path.join(repoRoot, 'src') + path.sep;

const originalJsLoader = Module._extensions['.js'];
Module._extensions['.js'] = function compileSrcEsm(mod, filename) {
  if (filename.startsWith(srcPrefix) || path.resolve(filename) === path.resolve(targetPath)) {
    const source = fs.readFileSync(filename, 'utf8');
    const transformed = babel.transformSync(source, {
      filename,
      presets: ['@babel/preset-env'],
    });
    return mod._compile(transformed.code, filename);
  }
  return originalJsLoader(mod, filename);
};

// Rewrite relative import of euclideanDistance when targetPath is outside src/algorithms/ml/knn/
const resolvedTarget = path.resolve(targetPath);
const canonicalTarget = path.join(repoRoot, 'src/algorithms/ml/knn/kNN.js');
let knnModule;
if (resolvedTarget === canonicalTarget) {
  knnModule = require(resolvedTarget);
} else {
  const rawSource = fs.readFileSync(resolvedTarget, 'utf8').replace(
    "../../math/euclidean-distance/euclideanDistance",
    path.join(repoRoot, "src/algorithms/math/euclidean-distance/euclideanDistance")
  );
  const transformed = babel.transformSync(rawSource, {
    filename: resolvedTarget,
    presets: ['@babel/preset-env'],
  });
  const mod = new Module(resolvedTarget, module);
  mod.filename = resolvedTarget;
  mod.paths = Module._nodeModulePaths(path.dirname(resolvedTarget));
  mod._compile(transformed.code, resolvedTarget);
  knnModule = mod.exports;
}

const kNN = knnModule.default;
const cases = JSON.parse(casesJson);

const observations = cases.map((tc) => {
  const ds1 = JSON.parse(JSON.stringify(tc.dataSet));
  const lb1 = JSON.parse(JSON.stringify(tc.labels));
  const q1 = JSON.parse(JSON.stringify(tc.toClassify));

  const ds2 = JSON.parse(JSON.stringify(tc.dataSet));
  const lb2 = JSON.parse(JSON.stringify(tc.labels));
  const q2 = JSON.parse(JSON.stringify(tc.toClassify));

  let actual1 = null;
  let actual2 = null;
  let actualType = null;
  let threw = false;
  let error = null;

  try {
    actual1 = kNN(ds1, lb1, q1, tc.k);
    actual2 = kNN(ds2, lb2, q2, tc.k);
    actualType = Array.isArray(actual1) ? 'array' : typeof actual1;
  } catch (err) {
    threw = true;
    error = err.message;
  }

  return {
    id: tc.id,
    actual_1: actual1,
    actual_2: actual2,
    actual_type: actualType,
    threw,
    error,
    dataSet_after: ds1,
    labels_after: lb1,
    toClassify_after: q1,
  };
});

process.stdout.write(`${JSON.stringify({ observations })}\n`);
"""


def js_to_fixed_2(value: float) -> float:
    """Round non-negative float to 2 decimal places matching JS Number(x.toFixed(2))."""
    d = Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return float(d)


def independent_knn_reference(data_set, labels, to_classify, k):
    """Independent kNN reference accounting for 2-decimal rounding and strict > tie-breaking."""
    distances = []
    for idx, point in enumerate(data_set):
        sq_sum = sum((point[d] - to_classify[d]) ** 2 for d in range(len(point)))
        dist = js_to_fixed_2(math.sqrt(sq_sum))
        distances.append((dist, idx, labels[idx]))

    # Python sort is TimSort (stable); sorting by (dist, idx) preserves dataSet order on ties.
    distances.sort(key=lambda entry: (entry[0], entry[1]))
    k_nearest = distances[:k]

    counts = {}
    top_class = 0
    top_count = 0
    for _, _, label in k_nearest:
        counts[label] = counts.get(label, 0) + 1
        if counts[label] > top_count:
            top_count = counts[label]
            top_class = label
    return top_class


def build_cases():
    """Build literal fixtures and 120 deterministic seeded property-based test cases."""
    cases = [
        {
            "id": "fixture_a_smallest_valid",
            "kind": "literal_fixture",
            "dataSet": [[0]],
            "labels": [7],
            "toClassify": [0],
            "k": 1,
            "expected": 7,
        },
        {
            "id": "fixture_b_ordinary",
            "kind": "literal_fixture",
            "dataSet": [[0, 0], [2, 0], [0, 2], [5, 5]],
            "labels": [1, 1, 2, 2],
            "toClassify": [1, 0],
            "k": 3,
            "expected": 1,
        },
    ]

    rng = random.Random(51004)
    for idx in range(120):
        if idx == 0:
            # Readable small generated case
            data_set = [[-1.0, 0.5], [1.5, -0.5], [0.0, 2.0]]
            labels = [2, 1, 2]
            to_classify = [0.0, 0.5]
            k = 2
        else:
            n = rng.randint(1, 12)
            dims = rng.randint(1, 4)
            k = rng.randint(1, n)
            data_set = [
                [rng.randint(-10, 10) / 2.0 for _ in range(dims)]
                for _ in range(n)
            ]
            labels = [rng.randint(1, 4) for _ in range(n)]
            to_classify = [rng.randint(-10, 10) / 2.0 for _ in range(dims)]

        expected = independent_knn_reference(data_set, labels, to_classify, k)
        cases.append(
            {
                "id": f"pbt_case_{idx:03d}",
                "kind": "property_based",
                "dataSet": data_set,
                "labels": labels,
                "toClassify": to_classify,
                "k": k,
                "expected": expected,
            }
        )

    return cases


def get_cmd_version(cmd):
    proc = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=False)
    return proc.stdout.strip() or proc.stderr.strip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", default=str(DEFAULT_TARGET))
    parser.add_argument("--no-write", action="store_true")
    args = parser.parse_args()

    target_path = Path(args.target).resolve()
    cases = build_cases()

    node_proc = subprocess.run(
        ["node", "-e", NODE_RUNNER_SCRIPT, str(REPO_ROOT), str(target_path)],
        input=json.dumps(cases),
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

    passed = 0
    failed = 0
    case_results = []

    for tc in cases:
        obs = observations[tc["id"]]
        type_ok = (not obs["threw"]) and (obs["actual_type"] == "number")
        pred_ok = obs["actual_1"] == tc["expected"]
        det_ok = obs["actual_2"] == obs["actual_1"]
        immut_ok = (
            obs["dataSet_after"] == tc["dataSet"]
            and obs["labels_after"] == tc["labels"]
            and obs["toClassify_after"] == tc["toClassify"]
        )
        ok = type_ok and pred_ok and det_ok and immut_ok
        if ok:
            passed += 1
        else:
            failed += 1
            print(
                f"[FAIL] {tc['id']}: expected={tc['expected']}, "
                f"actual_1={obs['actual_1']}, actual_2={obs['actual_2']}, "
                f"type={obs['actual_type']}, threw={obs['threw']} ({obs['error']}), "
                f"immut_ok={immut_ok}"
            )

        case_results.append(
            {
                "id": tc["id"],
                "kind": tc["kind"],
                "inputs": {
                    "dataSet": copy.deepcopy(tc["dataSet"]),
                    "labels": copy.deepcopy(tc["labels"]),
                    "toClassify": copy.deepcopy(tc["toClassify"]),
                    "k": tc["k"],
                },
                "expected": tc["expected"],
                "actual": {
                    "prediction_1": obs["actual_1"],
                    "prediction_2": obs["actual_2"],
                    "type": obs["actual_type"],
                    "threw": obs["threw"],
                    "error": obs["error"],
                },
                "checks": {
                    "type_ok": type_ok,
                    "prediction_ok": pred_ok,
                    "deterministic_ok": det_ok,
                    "immutable_ok": immut_ok,
                },
                "passed": ok,
            }
        )

    if not args.no_write:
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
                    "target": str(target_path.relative_to(REPO_ROOT)),
                    "versions": versions,
                    "total_cases": len(case_results),
                    "passed_cases": passed,
                    "failed_cases": failed,
                    "all_passed": failed == 0,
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

    print(f"Executed: {len(case_results)}, Passed: {passed}, Failed: {failed}")
    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()
