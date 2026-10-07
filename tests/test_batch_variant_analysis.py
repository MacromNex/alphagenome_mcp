#!/usr/bin/env python3
"""Regression test: submit_batch_variant_analysis must handle >1 variant.

BUG-T: the tool comma-joined the variant list and handed it to the
single-variant variant_effect_prediction.py, so every multi-variant batch died
with "Invalid variant format: chr1:1001000A>G,chr1:1001100C>T".
"""

import json
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from server import submit_batch_variant_analysis  # noqa: E402
from jobs.manager import job_manager  # noqa: E402


def main() -> int:
    failures = []
    variants = ["chr1:1001000A>G", "chr1:1001100C>T"]
    intervals = ["chr1:1000000-1002048", "chr1:1000000-1002048"]

    sub = submit_batch_variant_analysis(
        variants=variants, intervals=intervals, analysis_type="effects",
        job_name="unit_batch_variant",
    )
    job_id = sub["job_id"]

    status = None
    for _ in range(120):
        status = job_manager.get_job_status(job_id).get("status")
        if status in ("completed", "failed"):
            break
        time.sleep(0.5)

    if status != "completed":
        failures.append(f"job {job_id} status={status!r} metadata={job_manager._load_metadata(job_id)!r}")
    else:
        payload = job_manager.get_job_result(job_id).get("result", {})
        if payload.get("success") is not True:
            failures.append(f"batch payload not successful: {json.dumps(payload)[:300]}")
        info = payload.get("batch_info", {})
        if info.get("total_variants") != 2 or len(payload.get("results", [])) != 2:
            failures.append(f"batch_info/results wrong: {info} n={len(payload.get('results', []))}")

    if failures:
        print("FAIL: test_batch_variant_analysis")
        for item in failures:
            print("  -", item)
        return 1
    print("PASS: test_batch_variant_analysis")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
