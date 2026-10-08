#!/usr/bin/env python3
"""Regression test: a cancelled job must stay 'cancelled' (BUG-AE).

cancel_job() persists status=cancelled, but the worker thread is unblocked by
terminate(); process.returncode becomes -15, so the worker overwrote the status
with 'failed' ("Process exited with code -15").
"""

import sys
import tempfile
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from jobs.manager import JobManager  # noqa: E402

SLOW_SCRIPT = (
    "import argparse, json, time\n"
    "p = argparse.ArgumentParser()\n"
    "p.add_argument('--output'); p.add_argument('--pretty', action='store_true')\n"
    "a = p.parse_args()\n"
    "time.sleep(10)\n"
    "open(a.output, 'w').write(json.dumps({'success': True}))\n"
)


def main() -> int:
    failures = []

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        jm = JobManager(jobs_dir=tmp / "jobs")
        slow = tmp / "slow_script.py"
        slow.write_text(SLOW_SCRIPT)

        sub = jm.submit_job(script_path=str(slow), args={}, job_name="cancel_probe")
        job_id = sub["job_id"]

        status = None
        for _ in range(50):
            status = jm.get_job_status(job_id)["status"]
            if status == "running":
                break
            time.sleep(0.2)

        if status != "running":
            failures.append(f"job never reached 'running' (status={status!r}); probe inconclusive")
        else:
            jm.cancel_job(job_id)
            # give the worker thread time to (incorrectly) overwrite the status
            time.sleep(2.5)
            final = jm.get_job_status(job_id)["status"]
            if final != "cancelled":
                failures.append(
                    f"final status is {final!r} (expected 'cancelled'); "
                    f"error={jm._load_metadata(job_id).get('error')!r}"
                )

    if failures:
        print("FAIL: test_cancel_status")
        for item in failures:
            print("  -", item)
        return 1
    print("PASS: test_cancel_status")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
