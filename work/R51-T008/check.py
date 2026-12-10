#!/usr/bin/env python3
"""Focused regression & native test runner for src/algorithms/graph/kruskal/kruskal.js."""

import json
import re
import subprocess
import sys
from pathlib import Path

WORK_DIR = Path(__file__).resolve().parent
REPO_ROOT = WORK_DIR.parent.parent
RESULTS_PATH = WORK_DIR / "results.json"

PRECONDITIONS = [
    {
        "rule": "Undirected graph precondition / directed-graph error throw",
        "source": "src/algorithms/graph/kruskal/kruskal.js:12-14",
    },
    {
        "rule": "Edge sorting in increasing weight order via QuickSort",
        "source": "src/algorithms/graph/kruskal/kruskal.js:20-33",
    },
    {
        "rule": "DisjointSet initialization for all vertices",
        "source": "src/algorithms/graph/kruskal/kruskal.js:36-41",
    },
    {
        "rule": "Cycle-free MST edge selection and union",
        "source": "src/algorithms/graph/kruskal/kruskal.js:47-59",
    },
]

NODE_RUNNER_SCRIPT = r"""
const fs = require('fs');
const path = require('path');
const Module = require('module');
const babel = require('@babel/core');

const repoRoot = process.argv[1];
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

const Graph = require(path.join(repoRoot, 'src/data-structures/graph/Graph')).default;
const GraphVertex = require(path.join(repoRoot, 'src/data-structures/graph/GraphVertex')).default;
const GraphEdge = require(path.join(repoRoot, 'src/data-structures/graph/GraphEdge')).default;
const kruskal = require(path.join(repoRoot, 'src/algorithms/graph/kruskal/kruskal')).default;

function buildGraph(isDirected, edgesSpec) {
  const g = new Graph(isDirected);
  const vertices = {};
  edgesSpec.forEach(([u, v, w]) => {
    if (!vertices[u]) vertices[u] = new GraphVertex(u);
    if (!vertices[v]) vertices[v] = new GraphVertex(v);
    g.addEdge(new GraphEdge(vertices[u], vertices[v], w));
  });
  return g;
}

function snapshotGraph(g) {
  return {
    isDirected: g.isDirected,
    weight: g.getWeight(),
    vertices: g.getAllVertices().map((v) => v.getKey()),
    edges: g.getAllEdges().map((e) => e.getKey()),
    toString: g.toString(),
  };
}

function runCase(id, category, sourceRef, isDirected, edgesSpec, expected) {
  const g = buildGraph(isDirected, edgesSpec);
  const before = snapshotGraph(g);
  let actual;
  try {
    const mst = kruskal(g);
    actual = {
      threw: false,
      error: null,
      ...snapshotGraph(mst),
    };
  } catch (err) {
    actual = {
      threw: true,
      error: err.message,
      isDirected: null,
      weight: null,
      vertices: null,
      edges: null,
      toString: null,
    };
  }
  const after = snapshotGraph(g);
  return {
    id,
    category,
    source_ref: sourceRef,
    inputs: { isDirected, edges: edgesSpec },
    expected,
    actual,
    caller_preserved: JSON.stringify(before) === JSON.stringify(after),
  };
}

const cases = [
  runCase(
    'smallest_valid',
    'Smallest valid input',
    'src/algorithms/graph/kruskal/kruskal.js:17-61',
    false,
    [['A', 'B', 1]],
    { threw: false, error: null, isDirected: false, weight: 1, vertices: ['A', 'B'], edges: ['A_B'], toString: 'A,B' }
  ),
  runCase(
    'empty_graph_boundary',
    'Empty undirected graph boundary',
    'src/algorithms/graph/kruskal/kruskal.js:17,47,61',
    false,
    [],
    { threw: false, error: null, isDirected: false, weight: 0, vertices: [], edges: [], toString: '' }
  ),
  runCase(
    'directed_graph_failure_branch',
    'Documented failure branch (directed graph)',
    'src/algorithms/graph/kruskal/kruskal.js:12-14',
    true,
    [['A', 'B', 5]],
    { threw: true, error: "Kruskal's algorithms works only for undirected graphs", isDirected: null, weight: null, vertices: null, edges: null, toString: null }
  ),
  runCase(
    'ordinary_graph_after_failure',
    'Ordinary graph immediately after failure branch',
    'src/algorithms/graph/kruskal/kruskal.js:17-61',
    false,
    [['A', 'B', 1], ['B', 'C', 2], ['A', 'C', 4], ['C', 'D', 3]],
    { threw: false, error: null, isDirected: false, weight: 6, vertices: ['A', 'B', 'C', 'D'], edges: ['A_B', 'B_C', 'C_D'], toString: 'A,B,C,D' }
  ),
];

process.stdout.write(`${JSON.stringify({ cases }, null, 2)}\n`);
"""


def get_cmd_version(cmd):
    proc = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=False)
    return proc.stdout.strip() or proc.stderr.strip()


def main():
    install_cmd = ["npm", "ci"]
    print(f"Running clean install: {' '.join(install_cmd)}")
    install_proc = subprocess.run(install_cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=False)
    if install_proc.returncode != 0:
        print(f"FAIL: npm ci exited with {install_proc.returncode}", file=sys.stderr)
        print(install_proc.stdout, file=sys.stderr)
        print(install_proc.stderr, file=sys.stderr)
        sys.exit(install_proc.returncode)

    node_proc = subprocess.run(
        ["node", "-e", NODE_RUNNER_SCRIPT, str(REPO_ROOT)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if node_proc.returncode != 0:
        print(f"FAIL: Node runner exited with {node_proc.returncode}", file=sys.stderr)
        print(node_proc.stderr, file=sys.stderr)
        sys.exit(1)

    cases = json.loads(node_proc.stdout)["cases"]
    passed = 0
    failed = 0
    for c in cases:
        ok = (c["actual"] == c["expected"]) and c["caller_preserved"]
        c["passed"] = ok
        if ok:
            passed += 1
        else:
            failed += 1
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {c['id']} ({c['source_ref']}): caller_preserved={c['caller_preserved']}")

    print(f"\nFocused Regression Summary: {passed}/{len(cases)} passed, {failed} failed.")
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
        "tests_non_passing": int(tests_match.group(3)) - int(tests_match.group(2)),
    }

    print(
        f"Native Jest Summary: {jest_summary['tests_passed']}/{jest_summary['tests_total']} tests passed, "
        f"{jest_summary['tests_non_passing']} non-passing "
        f"({jest_summary['suites_passed']}/{jest_summary['suites_total']} suites)."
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
                "target": "src/algorithms/graph/kruskal/kruskal.js",
                "install_command": " ".join(install_cmd),
                "preconditions": PRECONDITIONS,
                "versions": versions,
                "focused_total": len(cases),
                "focused_passed": passed,
                "focused_failed": failed,
                "jest": jest_summary,
                "all_passed": failed == 0 and jest_summary["tests_non_passing"] == 0,
                "cases": cases,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    sys.exit(0 if failed == 0 and jest_summary["tests_non_passing"] == 0 else 1)


if __name__ == "__main__":
    main()
