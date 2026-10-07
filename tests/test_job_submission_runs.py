#!/usr/bin/env python3
"""Regression test: jobs must run with the active interpreter, not "python".

BUG-X: JobManager._start_job built the subprocess command as
``["python", script]``. When no ``python`` binary is on PATH (this project
ships its interpreter only as ``./env/bin/python``) every submitted job fails
immediately with ``[Errno 2] No such file or directory: 'python'``.
"""

import sys
import tempfile
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from jobs.manager import JobManager  # noqa: E402


def main() -> int:
    failures = []
    with tempfile.TemporaryDirectory() as tmp:
        jm = JobManager(jobs_dir=Path(tmp) / "jobs")
        script = str(PROJECT_ROOT / "scripts" / "dna_sequence_prediction.py")
        seq = "ATGCGATCGTAGCTAGCATGCAAATTTGGGCCCGTACGCATGCTAGCGATCGTAGCTAG"

        sub = jm.submit_job(
            script_path=script,
            args={"sequence": seq, "organism": "human"},
            job_name="unit_exec",
        )
        job_id = sub["job_id"]

        status = None
        for _ in range(60):
            status = jm.get_job_status(job_id).get("status")
            if status in ("completed", "failed"):
                break
            time.sleep(0.5)

        if status != "completed":
            failures.append(f"job did not complete: status={status!r} metadata={jm._load_metadata(job_id)!r}")
        else:
            res = jm.get_job_result(job_id)
            if res.get("status") != "success" or res.get("result", {}).get("success") is not True:
                failures.append(f"job result not successful: {res!r}")

    if failures:
        print("FAIL: test_job_submission_runs")
        for item in failures:
            print("  -", item)
        return 1
    print("PASS: test_job_submission_runs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
