#!/usr/bin/env python3
"""Focused check runner for R51-T001 (eulerianPath regression suite)."""

from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys
from typing import Any


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
WORK_DIR = REPO_ROOT / "work" / "R51-T001"
FIXTURES_PATH = WORK_DIR / "fixtures.json"
VERIFY_SCRIPT = WORK_DIR / "verify_fixtures.cjs"
FOCUSED_JEST_FILE = "src/algorithms/graph/eulerian-path/__test__/eulerianPath.test.js"


def run_cmd(cmd: list[str], capture: bool = True) -> subprocess.CompletedProcess[str]:
    """Run a command from REPO_ROOT without mutating files."""
    return subprocess.run(
        cmd,
        cwd=REPO_ROOT,
        text=True,
        capture_output=capture,
        check=False,
    )


def collect_versions() -> dict[str, str]:
    """Collect tool versions and git HEAD commit."""
    version_cmds = {
        "node": ["node", "-v"],
        "npm": ["npm", "-v"],
        "jest": ["npx", "jest", "--version"],
        "eslint": ["npx", "eslint", "--version"],
        "python3": ["python3", "--version"],
        "git_head": ["git", "rev-parse", "--short", "HEAD"],
    }
    versions: dict[str, str] = {}
    for name, cmd in version_cmds.items():
        proc = run_cmd(cmd)
        versions[name] = proc.stdout.strip() if proc.returncode == 0 else f"error({proc.returncode})"
    return versions


def compare_fixture(
    fixture: dict[str, Any],
    observation: dict[str, Any],
    simulate_failure: bool = False,
) -> dict[str, Any]:
    """Compare expected vs actual return value and mutation separately."""
    expected_return = fixture["expected_return"]
    expected_mutation = fixture["expected_mutation"]
    actual_return = observation["actual_return"]
    actual_mutation = observation["actual_mutation"]

    if simulate_failure and fixture["id"] == "smallest_valid":
        expected_return = {
            **expected_return,
            "vertex_keys": ["A", "WRONG_EXPECTED_FOR_FAILURE_TEST"],
        }

    return_match = actual_return == expected_return
    mutation_match = actual_mutation == expected_mutation
    passed = return_match and mutation_match

    return {
        "id": fixture["id"],
        "category": fixture["category"],
        "description": fixture["description"],
        "inputs": fixture["inputs"],
        "preconditions": fixture["preconditions"],
        "expected_return": expected_return,
        "actual_return": actual_return,
        "return_match": return_match,
        "expected_mutation": expected_mutation,
        "actual_mutation": actual_mutation,
        "mutation_match": mutation_match,
        "passed": passed,
    }


def write_summary(report: dict[str, Any]) -> None:
    """Write human-readable summary.md in work/R51-T001/."""
    lines: list[str] = [
        "# R51-T001 Verification Summary (`eulerianPath`)",
        "",
        f"- Target: `{report['target']}` (`eulerianPath` at line `{report['signature_line']}`)",
        f"- Overall Status: **{'PASS' if report['all_passed'] else 'FAIL'}**",
        f"- Focused Jest Command: `{report['focused_jest']['command']}` "
        f"(passed: {report['focused_jest']['num_passed_tests']}/{report['focused_jest']['num_total_tests']})",
        f"- Native Repo Test Command: `{report['native_tests']['command']}` "
        f"(passed: {report['native_tests']['num_passed_tests']}/{report['native_tests']['num_total_tests']})",
        f"- Lint Command: `{report['lint']['command']}` (exit code: {report['lint']['returncode']})",
        "",
        "## Tool Versions",
        "",
    ]
    for tool, ver in report["versions"].items():
        lines.append(f"- `{tool}`: `{ver}`")

    lines.extend(["", "## Fixture Checks (Return Values vs Observable Mutations)", ""])
    for check in report["fixture_checks"]:
        lines.append(f"### `{check['id']}` ({check['category']}) — {'PASS' if check['passed'] else 'FAIL'}")
        lines.append(f"- Inputs: `{json.dumps(check['inputs'])}`")
        lines.append("- Preconditions:")
        for pre in check["preconditions"]:
            lines.append(f"  - `{pre['source_line']}`: {pre['rule']}")
        lines.append(f"- Return Expected: `{json.dumps(check['expected_return'])}`")
        lines.append(f"- Return Actual:   `{json.dumps(check['actual_return'])}` (match={check['return_match']})")
        lines.append(f"- Mutation Expected: `{json.dumps(check['expected_mutation'])}`")
        lines.append(f"- Mutation Actual:   `{json.dumps(check['actual_mutation'])}` (match={check['mutation_match']})")
        lines.append("")

    (WORK_DIR / "summary.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run R51-T001 checks for eulerianPath.")
    parser.add_argument(
        "--simulate-failure",
        action="store_true",
        help="Inject a mismatched expectation to verify non-zero exit propagation.",
    )
    args = parser.parse_args()

    versions = collect_versions()
    (WORK_DIR / "versions.txt").write_text(
        "\n".join(f"{k}: {v}" for k, v in versions.items()) + "\n",
        encoding="utf-8",
    )

    fixtures_doc = json.loads(FIXTURES_PATH.read_text(encoding="utf-8"))
    obs_proc = run_cmd(["node", str(VERIFY_SCRIPT), str(FIXTURES_PATH)])
    if obs_proc.returncode != 0:
        sys.stderr.write(f"verify_fixtures.cjs failed:\n{obs_proc.stderr}\n")
        return obs_proc.returncode

    observations = {
        item["id"]: item for item in json.loads(obs_proc.stdout)["observations"]
    }

    fixture_checks: list[dict[str, Any]] = []
    for fixture in fixtures_doc["fixtures"]:
        check_result = compare_fixture(
            fixture,
            observations[fixture["id"]],
            simulate_failure=args.simulate_failure,
        )
        fixture_checks.append(check_result)

    focused_json_path = WORK_DIR / "jest-focused.json"
    focused_cmd = [
        "npx",
        "jest",
        FOCUSED_JEST_FILE,
        "--watchAll=false",
        "--json",
        f"--outputFile={focused_json_path}",
    ]
    focused_proc = run_cmd(focused_cmd)
    focused_data = json.loads(focused_json_path.read_text(encoding="utf-8")) if focused_json_path.exists() else {}

    full_json_path = WORK_DIR / "jest-full.json"
    native_cmd = [
        "npm",
        "test",
        "--",
        "--watchAll=false",
        "--json",
        f"--outputFile={full_json_path}",
    ]
    native_proc = run_cmd(native_cmd)
    native_data = json.loads(full_json_path.read_text(encoding="utf-8")) if full_json_path.exists() else {}

    lint_cmd = ["npm", "run", "lint"]
    lint_proc = run_cmd(lint_cmd)

    focused_passed_count = int(focused_data.get("numPassedTests", 0))
    focused_failed_count = int(focused_data.get("numFailedTests", 0))
    native_passed_count = int(native_data.get("numPassedTests", 0))
    native_failed_count = int(native_data.get("numFailedTests", 0))

    fixtures_all_passed = all(c["passed"] for c in fixture_checks)
    focused_ok = focused_proc.returncode == 0 and focused_passed_count > 0 and focused_failed_count == 0
    native_ok = native_proc.returncode == 0 and native_passed_count > 0 and native_failed_count == 0
    lint_ok = lint_proc.returncode == 0
    all_passed = fixtures_all_passed and focused_ok and native_ok and lint_ok

    report = {
        "target": fixtures_doc["target"],
        "function": fixtures_doc["function"],
        "signature_line": fixtures_doc["signature_line"],
        "versions": versions,
        "all_passed": all_passed,
        "fixture_checks": fixture_checks,
        "focused_jest": {
            "command": "npx jest src/algorithms/graph/eulerian-path/__test__/eulerianPath.test.js --watchAll=false",
            "returncode": focused_proc.returncode,
            "num_total_tests": int(focused_data.get("numTotalTests", 0)),
            "num_passed_tests": focused_passed_count,
            "num_failed_tests": focused_failed_count,
        },
        "native_tests": {
            "command": "npm test -- --watchAll=false",
            "returncode": native_proc.returncode,
            "num_total_tests": int(native_data.get("numTotalTests", 0)),
            "num_passed_tests": native_passed_count,
            "num_failed_tests": native_failed_count,
        },
        "lint": {
            "command": "npm run lint",
            "returncode": lint_proc.returncode,
        },
    }

    if not args.simulate_failure:
        (WORK_DIR / "results.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        write_summary(report)

    for check in fixture_checks:
        status = "PASS" if check["passed"] else "FAIL"
        print(
            f"[{status}] {check['id']} ({check['category']}): "
            f"return_match={check['return_match']}, mutation_match={check['mutation_match']}"
        )
        if not check["passed"]:
            print(f"  expected_return={check['expected_return']} actual_return={check['actual_return']}")
            print(f"  expected_mutation={check['expected_mutation']} actual_mutation={check['actual_mutation']}")

    print(
        f"Focused Jest ({report['focused_jest']['command']}): "
        f"rc={focused_proc.returncode}, passed={focused_passed_count}/{report['focused_jest']['num_total_tests']}"
    )
    print(
        f"Native Tests ({report['native_tests']['command']}): "
        f"rc={native_proc.returncode}, passed={native_passed_count}/{report['native_tests']['num_total_tests']}"
    )
    print(f"Lint ({report['lint']['command']}): rc={lint_proc.returncode}")

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
