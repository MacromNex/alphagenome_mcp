#!/usr/bin/env python3
"""
Script: batch_variant_analysis.py
Description: Run variant analysis for multiple variants inside a single job.

Each variant is delegated to the existing single-variant implementation
(variant_effect_prediction.py for "effects", variant_scoring.py for "scoring")
so behaviour stays identical to the documented single-variant CLI.

Usage:
    python scripts/batch_variant_analysis.py \
        --variants "chr1:1001000A>G,chr1:1001100C>T" \
        --intervals "chr1:1000000-1002048,chr1:1000000-1002048" \
        --analysis-type effects

Example:
    python scripts/batch_variant_analysis.py --variants "chr1:1001000A>G,chr1:1001100C>T" \
        --intervals "chr1:1000000-1002048,chr1:1000000-1002048" --pretty
"""

# ==============================================================================
# Minimal Imports (only essential packages)
# ==============================================================================
import argparse
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

sys.path.insert(0, str(Path(__file__).parent / "lib"))

from file_io import write_output
from utils import handle_error, report_failure, validate_organism
from variant_effect_prediction import run_variant_effect_prediction
from variant_scoring import run_variant_scoring

ANALYSIS_TYPES = ("effects", "scoring")


def _split_csv(value: Union[str, List[str]]) -> List[str]:
    """Split a comma-separated CLI value (already-joined by the caller)."""
    if isinstance(value, (list, tuple)):
        items: List[str] = []
        for element in value:
            items.extend(_split_csv(element))
        return items
    return [item.strip() for item in str(value).split(",") if item.strip()]


def run_batch_variant_analysis(
    variants: List[str],
    intervals: List[str],
    analysis_type: str = "effects",
    organism: str = "human",
    output_types: Optional[List[str]] = None,
    all_outputs: bool = False,
    api_key: Optional[str] = None,
    output_file: Optional[Union[str, Path]] = None,
    pretty: bool = False,
    **kwargs,
) -> Dict[str, Any]:
    """Run the chosen analysis for every (variant, interval) pair.

    Returns a batch payload ``{success, batch_info, results[]}`` where each
    entry of ``results`` is the unmodified single-variant result, annotated
    with the ``variant``/``interval``/``index`` that produced it.
    """
    script_name = "batch_variant_analysis.py"

    try:
        # Reject organisms the API does not support (BUG-Z)
        organism = validate_organism(organism)
        if analysis_type not in ANALYSIS_TYPES:
            raise ValueError(f"analysis_type must be one of {list(ANALYSIS_TYPES)}")
        if not variants:
            raise ValueError("No variants provided")
        if len(variants) != len(intervals):
            raise ValueError("Number of variants must match number of intervals")

        results = []
        for index, (variant, interval) in enumerate(zip(variants, intervals)):
            if analysis_type == "effects":
                single = run_variant_effect_prediction(
                    variant=variant,
                    interval=interval,
                    organism=organism,
                    output_types=output_types,
                    all_outputs=all_outputs,
                    api_key=api_key,
                )
            else:
                single = run_variant_scoring(
                    variant=variant,
                    interval=interval,
                    organism=organism,
                    api_key=api_key,
                )
            single = dict(single)
            single["variant"] = variant
            single["interval"] = interval
            single["index"] = index
            results.append(single)

        succeeded = sum(1 for item in results if item.get("success"))
        success = succeeded == len(results)
        payload: Dict[str, Any] = {
            "success": success,
            "batch_info": {
                "analysis_type": analysis_type,
                "total_variants": len(variants),
                "processed": len(results),
                "succeeded": succeeded,
                "failed": len(results) - succeeded,
                "organism": organism,
            },
            "results": results,
        }
        if not success:
            payload["error"] = f"{len(results) - succeeded} of {len(results)} variants failed"
        if output_file:
            output_path = Path(output_file)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            write_output(payload, output_path, pretty)
            payload["output_file"] = str(output_path)

        return payload

    except Exception as e:
        return handle_error(e, script_name)


# ==============================================================================
# CLI Interface
# ==============================================================================
def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Batch variant effect prediction
  python %(prog)s --variants "chr1:1001000A>G,chr1:1001100C>T" \\
      --intervals "chr1:1000000-1002048,chr1:1000000-1002048" --analysis-type effects

  # Batch pathogenicity scoring
  python %(prog)s --variants "chr1:1001000A>G,chr1:1001100C>T" \\
      --intervals "chr1:1000000-1002048,chr1:1000000-1002048" --analysis-type scoring
        """,
    )

    parser.add_argument('--variants', required=True,
                        help='Comma-separated variants in format chr:posREF>ALT')
    parser.add_argument('--intervals', required=True,
                        help='Comma-separated intervals (one per variant), format chr:start-end')
    parser.add_argument('--analysis-type', dest='analysis_type',
                        choices=list(ANALYSIS_TYPES), default='effects',
                        help='Type of analysis to run for every variant')
    parser.add_argument('--organism', default='human',
                        help='Target organism (default: human)')
    parser.add_argument('--output-types', nargs='*',
                        help='Output types for effects analysis (e.g. atac cage dnase)')
    parser.add_argument('--all-outputs', action='store_true',
                        help='Request all available output types (effects analysis)')
    parser.add_argument('--api-key', help='AlphaGenome API key (or ALPHAGENOME_API_KEY env var)')
    parser.add_argument('--output', '-o', help='Output file path (default: stdout)')
    parser.add_argument('--pretty', action='store_true', help='Pretty print JSON output')

    args = parser.parse_args()

    result = run_batch_variant_analysis(
        variants=_split_csv(args.variants),
        intervals=_split_csv(args.intervals),
        analysis_type=args.analysis_type,
        organism=args.organism,
        output_types=args.output_types,
        all_outputs=args.all_outputs,
        api_key=args.api_key,
        output_file=args.output,
        pretty=args.pretty,
    )

    if result.get('success', False):
        if args.output:
            print(f"✅ Success: {result.get('output_file') or args.output}")
        else:
            write_output(result, pretty=args.pretty)
    else:
        report_failure(result, args.output, args.pretty)
        sys.exit(1)


if __name__ == '__main__':
    main()
