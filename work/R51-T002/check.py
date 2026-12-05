#!/usr/bin/env python3
"""Focused check runner for R51-T002 (hammingDistance boundary cases)."""

from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys
from typing import Any


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
WORK_DIR = REPO_ROOT / "work" / "R51-T002"
FIXTURES_PATH = WORK_DIR / "fixtures.json"
VERIFY_SCRIPT = WORK_DIR / "verify_fixtures.cjs"
FOCUSED_JEST_FILE = "src/algorithms/string/hamming-distance/__test__/hammingDistance.test.js"


def run_cmd(cmd: list[str], capture: bool = True) -> subprocess.CompletedProcess[str]:
    """Run a command from REPO_ROOT without mutating tracked source files."""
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
    """Compare expected vs actual return/exception and non-mutation."""
    expected_return = dict(fixture["expected_return"])
    expected_mutation = dict(fixture["expected_mutation"])
    actual_return = observation["actual_return"]
    actual_mutation = observation["actual_mutation"]

    if simulate_failure and fixture["id"] == "fixture_gagcct_catcgt":
        expected_return["distance"] = 999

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


def write_summary(report: dict[str, Any], undefined_notes: list[str]) -> None:
    """Write human-readable summary.md in work/R51-T002/."""
    lines: list[str] = [
        "# R51-T002 Verification Summary (`hammingDistance`)",
        "",
        f"- Target: `{report['target']}` (`hammingDistance` at line `{report['signature_line']}`)",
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

    lines.extend([
        "",
        "## Boundary Table (Source Contract Citations)",
        "",
        "| Fixture ID | Category | Inputs `(a, b)` | Expected | Actual | Source Contract | Status |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ])
    for check in report["fixture_checks"]:
        inputs_str = f"`({json.dumps(check['inputs']['a'])}, {json.dumps(check['inputs']['b'])})`"
        if check["expected_return"]["threw"]:
            exp_str = f"Throws `{check['expected_return']['error']}`"
        else:
            exp_str = f"`{check['expected_return']['distance']}`"
        if check["actual_return"]["threw"]:
            act_str = f"Throws `{check['actual_return']['error']}`"
        else:
            act_str = f"`{check['actual_return']['distance']}`"
        cites = "; ".join(f"`{p['source_line']}`" for p in check["preconditions"])
        status = "PASS" if check["passed"] else "FAIL"
        lines.append(
            f"| `{check['id']}` | {check['category']} | {inputs_str} | {exp_str} | {act_str} | {cites} | **{status}** |"
        )

    lines.extend(["", "## Undefined / Out-of-Contract Behavior", ""])
    for note in undefined_notes:
        lines.append(f"- {note}")

    lines.extend(["", "## Detailed Fixture Observations", ""])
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
    parser = argparse.ArgumentParser(description="Run R51-T002 boundary checks for hammingDistance.")
    parser.add_argument(
        "--simulate-failure",
        action="store_true",
        help="Inject a mismatched expectation to verify non-zero exit propagation.",
    )
    args = parser.parse_args()

    versions = collect_versions()
    if not args.simulate_failure:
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
        if fixture["id"] not in observations:
            sys.stderr.write(f"Missing observation for fixture: {fixture['id']}\n")
            return 1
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
            "command": f"npx jest {FOCUSED_JEST_FILE} --watchAll=false",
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
        write_summary(report, fixtures_doc.get("undefined_behaviors_not_guarded", []))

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
