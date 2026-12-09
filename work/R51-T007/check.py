#!/usr/bin/env python3
"""Focused regression & documentation-example runner for src/data-structures/lru-cache/LRUCache.js."""

import json
import re
import subprocess
import sys
from pathlib import Path

WORK_DIR = Path(__file__).resolve().parent
REPO_ROOT = WORK_DIR.parent.parent
INPUTS_PATH = WORK_DIR / "inputs.json"
RESULTS_PATH = WORK_DIR / "results.json"
VERSIONS_PATH = WORK_DIR / "versions.txt"
README_PATH = REPO_ROOT / "src/data-structures/lru-cache/README.md"

NODE_CHECK_SCRIPT = r"""
const assert = require('assert');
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

const LRUCache = require(
  path.join(repoRoot, 'src/data-structures/lru-cache/LRUCache'),
).default;

const results = { checks: [] };
function record(name, passed, expected, actual) {
  results.checks.push({ name, passed, expected, actual });
  assert.strictEqual(passed, true, `Check failed: ${name} (expected=${JSON.stringify(expected)}, actual=${JSON.stringify(actual)})`);
}

// 1. Three distinct nodes A, B, C & strict reference equality checks
const cache = new LRUCache(3);
record('initial_size', cache.size === 0, 0, cache.size);
record('initial_sentinels_empty', cache.head.next === null && cache.tail.prev === null, true, cache.head.next === null && cache.tail.prev === null);
record('sentinel_distinct', cache.head !== cache.tail, true, cache.head !== cache.tail);

cache.set('A', 1);
record('size_after_A', cache.size === 1, 1, cache.size);
cache.set('B', 2);
record('size_after_B', cache.size === 2, 2, cache.size);
cache.set('C', 3);
record('size_after_C', cache.size === 3, 3, cache.size);

const nodeA = cache.nodesMap.A;
const nodeB = cache.nodesMap.B;
const nodeC = cache.nodesMap.C;

record('distinct_nodes_ABC', nodeA !== nodeB && nodeB !== nodeC && nodeA !== nodeC, true, nodeA !== nodeB && nodeB !== nodeC && nodeA !== nodeC);
record('exact_node_values', nodeA.val === 1 && nodeB.val === 2 && nodeC.val === 3, { A: 1, B: 2, C: 3 }, { A: nodeA.val, B: nodeB.val, C: nodeC.val });

// Forward next links (strict reference equality)
const forwardLinksOk = (
  cache.head.next === nodeA
  && nodeA.next === nodeB
  && nodeB.next === nodeC
  && nodeC.next === cache.tail
  && cache.tail.next === null
);
record('forward_next_links_strict_ref', forwardLinksOk, true, forwardLinksOk);

// Backward prev links (strict reference equality)
const backwardLinksOk = (
  cache.tail.prev === nodeC
  && nodeC.prev === nodeB
  && nodeB.prev === nodeA
  && nodeA.prev === cache.head
  && cache.head.prev === null
);
record('backward_prev_links_strict_ref', backwardLinksOk, true, backwardLinksOk);

// Sentinel properties
const sentinelsOk = cache.head.key === undefined && cache.tail.key === undefined;
record('sentinel_key_undefined', sentinelsOk, true, sentinelsOk);

// 2. Capacity-1 cache behavior
const single = new LRUCache(1);
single.set('A', 1);
const singleA = single.nodesMap.A;
const singleAOk = (
  single.size === 1
  && single.head.next === singleA
  && single.tail.prev === singleA
  && singleA.prev === single.head
  && singleA.next === single.tail
);
record('capacity_1_after_A', singleAOk, true, singleAOk);

single.set('B', 2);
const singleB = single.nodesMap.B;
const singleBOk = (
  single.size === 1
  && single.nodesMap.A === undefined
  && single.get('A') === undefined
  && single.head.next === singleB
  && single.tail.prev === singleB
  && singleB.prev === single.head
  && singleB.next === single.tail
  && single.get('B') === 2
);
record('capacity_1_after_B_evicts_A', singleBOk, true, singleBOk);

// 3. Execute documentation example from README.md
const readmeText = fs.readFileSync(path.join(repoRoot, 'src/data-structures/lru-cache/README.md'), 'utf8');
const match = readmeText.match(/#### Worked Example[\s\S]*?```javascript\n([\s\S]*?)\n```/);
assert.ok(match, 'Worked Example code block not found in README.md');
const docCode = match[1].replace(
  "import LRUCache from './LRUCache';",
  "const LRUCache = require(path.join(repoRoot, 'src/data-structures/lru-cache/LRUCache')).default;"
);
const logs = [];
const customConsole = { log: (...args) => logs.push(args.map((x) => String(x)).join(' ')) };
const fn = new Function('require', 'path', 'repoRoot', 'console', docCode);
fn(require, path, repoRoot, customConsole);

results.doc_stdout = logs;

// 4. Execute @example JSDoc worked example from LRUCache.js
const jsSource = fs.readFileSync(path.join(repoRoot, 'src/data-structures/lru-cache/LRUCache.js'), 'utf8');
const jsMatch = jsSource.match(/\* @example\n([\s\S]*?)\n \*\/\nclass LinkedListNode/);
assert.ok(jsMatch, '@example block not found on LinkedListNode in LRUCache.js');
const jsExampleLines = jsMatch[1]
  .split('\n')
  .map((line) => line.replace(/^\s*\* ?/, ''))
  .filter((line) => !line.startsWith('// Output:') && !['// A -> B -> C', '// C <- B <- A', '// 3 1 2 3'].includes(line));
const jsDocCode = jsExampleLines.join('\n').replace(
  "import LRUCache from './LRUCache';",
  "const LRUCache = require(path.join(repoRoot, 'src/data-structures/lru-cache/LRUCache')).default;"
);
const jsLogs = [];
const jsConsole = { log: (...args) => jsLogs.push(args.map((x) => String(x)).join(' ')) };
const jsFn = new Function('require', 'path', 'repoRoot', 'console', jsDocCode);
jsFn(require, path, repoRoot, jsConsole);
results.jsdoc_stdout = jsLogs;

process.stdout.write(`${JSON.stringify(results, null, 2)}\n`);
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
    summary_lines = [
        line
        for line in combined.splitlines()
        if line.startswith(("Test Suites:", "Tests:", "Snapshots:", "Time:", "Ran all test suites"))
    ]
    return {
        "command": " ".join(jest_cmd),
        "returncode": proc.returncode,
        "suites_failed": int(suites_match.group(1) or 0),
        "suites_passed": int(suites_match.group(2)),
        "suites_total": int(suites_match.group(3)),
        "tests_failed": int(tests_match.group(1) or 0),
        "tests_passed": int(tests_match.group(2)),
        "tests_total": int(tests_match.group(3)),
        "summary_lines": summary_lines,
    }


def main():
    inputs_doc = json.loads(INPUTS_PATH.read_text(encoding="utf-8"))
    expected_doc_stdout = inputs_doc["expected_doc_stdout"]

    node_proc = subprocess.run(
        ["node", "-e", NODE_CHECK_SCRIPT, str(REPO_ROOT)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if node_proc.returncode != 0:
        print(f"FAIL: Node check script exited with {node_proc.returncode}", file=sys.stderr)
        print(node_proc.stderr, file=sys.stderr)
        sys.exit(1)

    node_data = json.loads(node_proc.stdout)
    checks = node_data["checks"]
    doc_stdout = node_data["doc_stdout"]
    doc_stdout_ok = doc_stdout == expected_doc_stdout
    checks.append(
        {
            "name": "doc_example_exact_stdout",
            "passed": doc_stdout_ok,
            "expected": expected_doc_stdout,
            "actual": doc_stdout,
        }
    )
    expected_jsdoc_stdout = ["A -> B -> C", "C <- B <- A", "3 1 2 3"]
    jsdoc_stdout = node_data["jsdoc_stdout"]
    jsdoc_stdout_ok = jsdoc_stdout == expected_jsdoc_stdout
    checks.append(
        {
            "name": "jsdoc_example_exact_stdout",
            "passed": jsdoc_stdout_ok,
            "expected": expected_jsdoc_stdout,
            "actual": jsdoc_stdout,
        }
    )

    passed = sum(1 for c in checks if c["passed"])
    failed = len(checks) - passed
    for c in checks:
        status = "PASS" if c["passed"] else "FAIL"
        print(f"[{status}] {c['name']}: expected={c['expected']} actual={c['actual']}")

    print(f"\nFocused Checks Summary: {passed}/{len(checks)} passed, {failed} failed.")
    if failed != 0:
        sys.exit(1)

    jest_summary = run_jest_suite()
    print(
        f"Jest Summary: {jest_summary['tests_passed']}/{jest_summary['tests_total']} tests passed "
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
                "target": inputs_doc["target"],
                "doc_example": inputs_doc["doc_example"],
                "versions": versions,
                "total_checks": len(checks),
                "passed_checks": passed,
                "failed_checks": failed,
                "all_passed": failed == 0 and jest_summary["tests_failed"] == 0,
                "jest": jest_summary,
                "checks": checks,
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
