#!/usr/bin/env python3
"""The package exposes one version and the MCP server reports it."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import src  # noqa: E402
from src.server import mcp  # noqa: E402


def main() -> int:
    failures = []
    if not isinstance(getattr(src, "__version__", None), str) or not src.__version__:
        failures.append(f"src.__version__ missing/invalid: {getattr(src, '__version__', None)!r}")
    reported = getattr(mcp, "version", None)
    if reported != src.__version__:
        failures.append(f"server version {reported!r} != src.__version__ {src.__version__!r}")

    if failures:
        print("FAIL: test_version")
        for item in failures:
            print("  -", item)
        return 1
    print(f"PASS: test_version (version={src.__version__})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
