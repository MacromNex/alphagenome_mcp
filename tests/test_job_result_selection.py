#!/usr/bin/env python3
"""Regression test: get_job_result must return result.json, not metadata.json.

BUG-R: a job directory holds both ``metadata.json`` (bookkeeping) and
``result.json`` (the script payload). Picking the first ``*.json`` by directory
order returned ``metadata.json``, so ``get_job_result()`` reported
``success=False`` and pointed ``output_file`` at the metadata sidecar.
"""

import json
import sys
import tempfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from jobs.manager import JobManager  # noqa: E402


def _write(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload))


def main() -> int:
    failures = []

    with tempfile.TemporaryDirectory() as tmp:
        jobs_dir = Path(tmp) / "jobs"
        jm = JobManager(jobs_dir=jobs_dir)

        job_id = "testjob1"
        job_dir = jobs_dir / job_id
        job_dir.mkdir(parents=True)

        # metadata.json deliberately has NO top-level "success" key.
        _write(job_dir / "metadata.json", {
            "job_id": job_id,
            "job_name": "unit",
            "script": "x.py",
            "status": "completed",
            "submitted_at": "t0",
            "started_at": "t1",
            "completed_at": "t2",
            "error": None,
        })
        _write(job_dir / "result.json", {"success": True, "result": {"answer": 42}})

        res = jm.get_job_result(job_id)
        if res.get("status") != "success":
            failures.append(f"status != success: {res}")
        if Path(str(res.get("output_file", ""))).name != "result.json":
            failures.append(f"output_file is not result.json: {res.get('output_file')!r}")
        if res.get("result", {}).get("success") is not True:
            failures.append(f"payload success not surfaced: {res.get('result')!r}")

    if failures:
        print("FAIL: test_job_result_selection")
        for item in failures:
            print("  -", item)
        return 1
    print("PASS: test_job_result_selection")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
