# Demo Data Directory

This directory contains sample data files for testing the AlphaGenome MCP tools.

## Files

### sample_sequence.txt
- **Purpose**: Single DNA sequence for testing sequence prediction
- **Format**: Plain text, single line
- **Usage**: Used with `use_case_1_dna_sequence_prediction.py --input examples/data/sample_sequence.txt`

### sequences.txt
- **Purpose**: Multiple DNA sequences for batch analysis
- **Format**: One sequence per line, comments start with #
- **Usage**: Used with `use_case_5_batch_sequence_analysis.py --input examples/data/sequences.txt`

## Example Commands

```bash
# Test single sequence prediction
python examples/use_case_1_dna_sequence_prediction.py --input examples/data/sample_sequence.txt --output-types atac cage

# Test batch sequence analysis
python examples/use_case_5_batch_sequence_analysis.py --input examples/data/sequences.txt --max-workers 3

# Test genomic interval analysis (using coordinates)
python examples/use_case_2_genomic_interval_analysis.py --interval chr1:1000000-1002048 --output-types atac

# Test variant effect prediction
python examples/use_case_3_variant_effect_prediction.py --variant chr1:1001000A>G --interval chr1:1000000-1002048

# Test variant scoring
python examples/use_case_4_variant_scoring.py --variant chr1:1001000A>G --interval chr1:1000000-1002048

# Test output metadata retrieval
python examples/use_case_6_output_metadata.py --organism human --parse
```

## Notes

- All tools require an AlphaGenome API key, which can be set via the `ALPHAGENOME_API_KEY` environment variable
- The demo sequences are synthetic and designed for testing purposes
- Interval coordinates follow the AlphaGenome API conventions (0-based start, exclusive end)
- Recommended interval sizes are 2KB (2048bp), 16KB, 131KB, 524KB, or 1MB