#!/usr/bin/env python3
"""Automated integration test runner for AlphaGenome MCP server."""

import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Any

class MCPTestRunner:
    """Automated test runner for MCP server integration."""

    def __init__(self, server_name: str = "AlphaGenome-MCP-Server"):
        self.server_name = server_name
        self.results = {
            "test_date": datetime.now(timezone.utc).isoformat(),
            "server_name": server_name,
            "tests": {},
            "issues": [],
            "summary": {}
        }
        self.project_root = Path(__file__).parent.parent

    def log(self, message: str, level: str = "INFO"):
        """Log a message with timestamp."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {level}: {message}")

    def test_server_startup(self) -> bool:
        """Test that server starts without errors."""
        self.log("Testing server startup...")
        try:
            cmd = [
                sys.executable, "-c",
                "from src.server import mcp; print(f'Server {mcp.name} loaded successfully')"
            ]
            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=30,
                cwd=self.project_root
            )
            success = result.returncode == 0
            self.results["tests"]["server_startup"] = {
                "status": "passed" if success else "failed",
                "output": result.stdout.strip() if result.stdout else "",
                "error": result.stderr.strip() if result.stderr else "",
                "return_code": result.returncode
            }
            if success:
                self.log("✅ Server startup test passed")
            else:
                self.log("❌ Server startup test failed", "ERROR")
                self.log(f"Error: {result.stderr}", "ERROR")
            return success
        except Exception as e:
            self.results["tests"]["server_startup"] = {
                "status": "error",
                "error": str(e)
            }
            self.log(f"❌ Server startup test error: {e}", "ERROR")
            return False

    def test_tool_import(self) -> bool:
        """Test that all tool modules can be imported."""
        self.log("Testing tool imports...")
        try:
            cmd = [
                sys.executable, "-c",
                """
import sys
sys.path.insert(0, 'scripts')
modules = [
    'dna_sequence_prediction',
    'genomic_interval_analysis',
    'variant_effect_prediction',
    'variant_scoring',
    'batch_sequence_analysis',
    'batch_variant_analysis',
    'output_metadata'
]
for module in modules:
    try:
        __import__(module)
        print(f'{module}: OK')
    except Exception as e:
        print(f'{module}: FAILED - {e}')
        """
            ]
            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=30,
                cwd=self.project_root
            )
            success = "FAILED" not in result.stdout
            self.results["tests"]["tool_imports"] = {
                "status": "passed" if success else "failed",
                "output": result.stdout.strip(),
                "error": result.stderr.strip() if result.stderr else ""
            }
            if success:
                self.log("✅ Tool imports test passed")
            else:
                self.log("❌ Tool imports test failed", "ERROR")
            return success
        except Exception as e:
            self.results["tests"]["tool_imports"] = {
                "status": "error",
                "error": str(e)
            }
            self.log(f"❌ Tool imports test error: {e}", "ERROR")
            return False

    def test_claude_code_registration(self) -> bool:
        """Test that server is registered in Claude Code."""
        self.log("Testing Claude Code registration...")
        try:
            result = subprocess.run(
                ["claude", "mcp", "list"],
                capture_output=True, text=True, timeout=30
            )
            # Claude Code renders the healthy state as U+2714 (✔) in some
            # versions and U+2713 (✓) in others, so accept either mark and
            # treat an explicit connection failure as failure.
            line = next((l for l in result.stdout.splitlines()
                         if self.server_name in l), "")
            connected = bool(line) and ("✔" in line or "✓" in line) \
                and "Failed to connect" not in line
            success = bool(line) and connected
            self.results["tests"]["claude_code_registration"] = {
                "status": "passed" if success else "failed",
                "output": result.stdout.strip(),
                "error": result.stderr.strip() if result.stderr else "",
                "found_server": bool(line),
                "server_connected": connected
            }
            if success:
                self.log("✅ Claude Code registration test passed")
            else:
                self.log("❌ Claude Code registration test failed", "ERROR")
            return success
        except Exception as e:
            self.results["tests"]["claude_code_registration"] = {
                "status": "error",
                "error": str(e)
            }
            self.log(f"❌ Claude Code registration test error: {e}", "ERROR")
            return False

    def test_job_manager(self) -> bool:
        """Test job manager functionality."""
        self.log("Testing job manager...")
        try:
            cmd = [
                sys.executable, "-c",
                """
import sys
sys.path.insert(0, 'src')
from jobs.manager import job_manager
print('Job manager loaded successfully')
print(f'Jobs directory: {job_manager.jobs_dir}')
jobs = job_manager.list_jobs()
print(f'Current jobs: {len(jobs.get("jobs", []))}')
"""
            ]
            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=30,
                cwd=self.project_root
            )
            success = result.returncode == 0
            self.results["tests"]["job_manager"] = {
                "status": "passed" if success else "failed",
                "output": result.stdout.strip(),
                "error": result.stderr.strip() if result.stderr else ""
            }
            if success:
                self.log("✅ Job manager test passed")
            else:
                self.log("❌ Job manager test failed", "ERROR")
            return success
        except Exception as e:
            self.results["tests"]["job_manager"] = {
                "status": "error",
                "error": str(e)
            }
            self.log(f"❌ Job manager test error: {e}", "ERROR")
            return False

    def test_example_data(self) -> bool:
        """Test that every documented example data file exists and is non-empty."""
        self.log("Testing example data availability...")
        try:
            examples_dir = self.project_root / "examples" / "data"
            # Exactly the files documented in README "Demo Data" and surfaced by
            # the get_example_data MCP tool.
            test_files = [
                "sample_sequence.txt",
                "sequences.txt",
                "test_sequence_16k.txt",
                "test_sequences_16k.txt",
            ]

            missing_files = []
            empty_files = []
            existing_files = []

            for file_name in test_files:
                file_path = examples_dir / file_name
                if not file_path.exists():
                    missing_files.append(str(file_path))
                elif file_path.stat().st_size == 0:
                    empty_files.append(str(file_path))
                else:
                    existing_files.append(str(file_path))

            success = not missing_files and not empty_files
            self.results["tests"]["example_data"] = {
                "status": "passed" if success else "failed",
                "examples_dir": str(examples_dir),
                "existing_files": existing_files,
                "missing_files": missing_files,
                "empty_files": empty_files,
                "examples_dir_exists": examples_dir.exists()
            }
            if success:
                self.log(f"✅ Example data test passed ({len(existing_files)}/{len(test_files)} files)")
            else:
                self.log(f"❌ Example data test failed (missing={missing_files}, empty={empty_files})", "ERROR")
            return success
        except Exception as e:
            self.results["tests"]["example_data"] = {
                "status": "error",
                "error": str(e)
            }
            self.log(f"❌ Example data test error: {e}", "ERROR")
            return False

    def test_mock_mode(self) -> bool:
        """Test that mock mode is properly enabled."""
        self.log("Testing mock mode configuration...")
        try:
            cmd = [
                sys.executable, "-c",
                """
import sys
sys.path.insert(0, 'src')

# Import server which sets mock mode
from server import mcp
import os

# Check after server import
mock_enabled = os.environ.get('ALPHAGENOME_USE_MOCK', 'false')
print(f'Mock mode: {mock_enabled}')
print('Mock mode enabled' if mock_enabled == 'true' else 'Mock mode disabled')
"""
            ]
            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=10,
                cwd=self.project_root
            )
            success = "Mock mode enabled" in result.stdout
            self.results["tests"]["mock_mode"] = {
                "status": "passed" if success else "failed",
                "output": result.stdout.strip(),
                "mock_enabled": success
            }
            if success:
                self.log("✅ Mock mode test passed")
            else:
                self.log("❌ Mock mode test failed", "ERROR")
            return success
        except Exception as e:
            self.results["tests"]["mock_mode"] = {
                "status": "error",
                "error": str(e)
            }
            self.log(f"❌ Mock mode test error: {e}", "ERROR")
            return False

    def run_all_tests(self) -> Dict[str, Any]:
        """Run all integration tests."""
        self.log(f"Starting integration tests for {self.server_name}")
        self.log("=" * 60)

        tests = [
            ("Server Startup", self.test_server_startup),
            ("Tool Imports", self.test_tool_import),
            ("Claude Code Registration", self.test_claude_code_registration),
            ("Job Manager", self.test_job_manager),
            ("Example Data", self.test_example_data),
            ("Mock Mode", self.test_mock_mode)
        ]

        passed = 0
        failed = 0

        for test_name, test_func in tests:
            self.log(f"Running {test_name} test...")
            try:
                if test_func():
                    passed += 1
                else:
                    failed += 1
            except Exception as e:
                self.log(f"❌ {test_name} test crashed: {e}", "ERROR")
                failed += 1
            self.log("-" * 40)

        # Calculate summary
        total = passed + failed
        self.results["summary"] = {
            "total_tests": total,
            "passed": passed,
            "failed": failed,
            "pass_rate": f"{passed/total*100:.1f}%" if total > 0 else "N/A",
            "ready_for_production": failed == 0
        }

        self.log("=" * 60)
        self.log(f"Integration Tests Complete:")
        self.log(f"  Total: {total}")
        self.log(f"  Passed: {passed}")
        self.log(f"  Failed: {failed}")
        self.log(f"  Pass Rate: {self.results['summary']['pass_rate']}")
        if failed == 0:
            self.log("🎉 ALL TESTS PASSED - Ready for production!")
        else:
            self.log(f"⚠️  {failed} test(s) failed - Review issues before production")

        return self.results

    def save_report(self, output_file: str = "reports/step7_integration_tests.json"):
        """Save test results to file."""
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w') as f:
            json.dump(self.results, f, indent=2)

        self.log(f"Test report saved to {output_path}")
        return str(output_path)

def main():
    """Main test runner entry point."""
    runner = MCPTestRunner()
    results = runner.run_all_tests()

    # Save results
    report_path = runner.save_report()

    # Exit with error code if tests failed
    if results["summary"]["failed"] > 0:
        sys.exit(1)
    else:
        sys.exit(0)

if __name__ == "__main__":
    main()