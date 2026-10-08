#!/usr/bin/env python3
"""Regression test: every script must reject an unsupported --organism.

BUG-Z: validate_organism() was only wired into output_metadata.py, so the other
scripts accepted anything (e.g. organism="banana") and the mock client happily
returned a "successful" result for an organism the API does not support.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))
sys.path.insert(0, str(PROJECT_ROOT / "scripts" / "lib"))

from dna_sequence_prediction import run_dna_sequence_prediction  # noqa: E402
from genomic_interval_analysis import run_genomic_interval_analysis  # noqa: E402
from variant_effect_prediction import run_variant_effect_prediction  # noqa: E402
from variant_scoring import run_variant_scoring  # noqa: E402
from batch_sequence_analysis import run_batch_sequence_analysis  # noqa: E402
from batch_variant_analysis import run_batch_variant_analysis  # noqa: E402

SEQ = "ATGCGATCGTAGCTAGCATGC"
VAR = "chr1:1001000A>G"
IVL = "chr1:1000000-1002048"
SEQ_FILE = str(PROJECT_ROOT / "examples" / "data" / "sequences.txt")


def _cases(organism):
    return [
        ("dna_sequence_prediction",
         lambda: run_dna_sequence_prediction(input_sequence=SEQ, organism=organism)),
        ("genomic_interval_analysis",
         lambda: run_genomic_interval_analysis(interval=IVL, organism=organism)),
        ("variant_effect_prediction",
         lambda: run_variant_effect_prediction(variant=VAR, interval=IVL, organism=organism)),
        ("variant_scoring",
         lambda: run_variant_scoring(variant=VAR, interval=IVL, organism=organism)),
        ("batch_sequence_analysis",
         lambda: run_batch_sequence_analysis(input_file=SEQ_FILE, organism=organism)),
        ("batch_variant_analysis",
         lambda: run_batch_variant_analysis(variants=[VAR], intervals=[IVL], organism=organism)),
    ]


def main() -> int:
    failures = []

    for name, call in _cases("banana"):
        res = call()
        if res.get("success") is True:
            failures.append(f"{name}: accepted organism='banana' (success=True)")
        elif not res.get("error"):
            failures.append(f"{name}: rejected but no error message: {res}")

    for name, call in _cases("Human"):  # case-insensitive canonical form
        res = call()
        if res.get("success") is not True:
            failures.append(f"{name}: rejected valid organism 'Human': {res.get('error')}")

    if failures:
        print("FAIL: test_organism_validation")
        for item in failures:
            print("  -", item)
        return 1
    print("PASS: test_organism_validation")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
