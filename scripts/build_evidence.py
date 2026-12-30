#!/usr/bin/env python3
"""Generate a source manifest and test execution evidence record."""

import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, cwd=ROOT, text=True, capture_output=True)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    revision = run(["git", "rev-parse", "HEAD"])
    branch = run(["git", "branch", "--show-current"])
    status = run(["git", "status", "--porcelain=v1"])
    test = run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", ".", "-v"])
    corrected_test = run([
        sys.executable,
        "-m",
        "unittest",
        "discover",
        "-s",
        "tests_corrected",
        "-t",
        ".",
        "-v",
    ])
    compile_result = run([sys.executable, "-m", "compileall", "-q", "foundations", "tests"])

    files = sorted(
        path for path in ROOT.rglob("*")
        if path.is_file() and ".git" not in path.parts
    )
    manifest = {
        str(path.relative_to(ROOT)): sha256(path)
        for path in files
    }

    evidence_dir = ROOT / "evidence" / "build-5.1"
    evidence_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    report = {
        "BUILD_ID": "SWI-BUILD-5.1",
        "SOURCE_REVISION": revision.stdout.strip(),
        "SOURCE_BRANCH": branch.stdout.strip(),
        "CREATED_UTC": timestamp,
        "WORKING_TREE_STATUS": status.stdout,
        "TEST_RETURN_CODE": test.returncode,
        "TEST_OUTPUT": test.stdout + test.stderr,
        "CORRECTED_TEST_RETURN_CODE": corrected_test.returncode,
        "CORRECTED_TEST_OUTPUT": corrected_test.stdout + corrected_test.stderr,
        "COMPILE_RETURN_CODE": compile_result.returncode,
        "COMPILE_OUTPUT": compile_result.stdout + compile_result.stderr,
        "AUTHENTICATION": "NOT_ESTABLISHED",
        "AUTHORIZATION": "NOT_ESTABLISHED",
        "PROVEN": "NOT_ESTABLISHED",
        "SEALED": "NO",
        "PRODUCTION_AUTHORIZED": "NO",
        "LIVE_SIM_OPERATION": "NOT_AUTHORIZED",
    }

    manifest_path = evidence_dir / "source-manifest.json"
    report_path = evidence_dir / "test-execution.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    print(json.dumps({
        "SOURCE_REVISION": report["SOURCE_REVISION"],
        "TEST_RETURN_CODE": test.returncode,
        "MANIFEST": str(manifest_path),
        "REPORT": str(report_path),
    }, indent=2))
    return test.returncode


if __name__ == "__main__":
    raise SystemExit(main())
