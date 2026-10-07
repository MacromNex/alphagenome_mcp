# AlphaGenome MCP Server Test Prompts

## Tool Discovery Tests

### Prompt 1: List All Tools
```
What MCP tools are available from AlphaGenome-MCP-Server? Give me a brief description of each.
```

### Prompt 2: Tool Details
```
Explain how to use the predict_dna_sequence tool, including all parameters and expected inputs.
```

### Prompt 3: Get Supported Organisms
```
What organisms are supported by the AlphaGenome MCP server?
```

## Sync Tool Tests (Fast Operations)

### Prompt 4: Basic DNA Sequence Prediction
```
Use predict_dna_sequence with sequence="ATGCGATCGTAGCTAGCGACGATCGATCGATCGATCGAT" and organism="human"
```

### Prompt 5: Genomic Interval Analysis
```
Use analyze_genomic_interval with interval="chr1:1000000-1002048" and organism="human"
```

### Prompt 6: Variant Effect Prediction
```
Use predict_variant_effects with variant="chr1:1001000A>G", interval="chr1:1000000-1002048", and organism="human"
```

### Prompt 7: Variant Pathogenicity Scoring
```
Use score_variant_pathogenicity with variant="chr1:1001000A>G", interval="chr1:1000000-1002048", and organism="human"
```

### Prompt 8: Get Output Metadata
```
Use get_output_metadata with organism="human" to see available output types
```

### Prompt 9: Error Handling - Invalid Sequence
```
Try predict_dna_sequence with an invalid DNA sequence: sequence="ATGXYZ123"
```

### Prompt 10: Error Handling - Invalid Interval
```
Try analyze_genomic_interval with interval="invalid_format"
```

### Prompt 11: Validation Tool
```
Use validate_genomic_inputs to validate:
- sequence: "ATGCGATCGTAGC"
- variant: "chr1:1001000A>G"
- interval: "chr1:1000000-1002048"
```

## Submit API Tests (Long-Running Operations)

### Prompt 12: Submit DNA Sequence Job
```
Submit a DNA sequence prediction job using submit_dna_sequence_prediction with:
- sequence: "ATGCGATCGTAGCTAGCGACGATCGATCGATCGATCGATCGATCGATCGATCGATCGAT"
- organism: "human"
- job_name: "test_dna_prediction"
```

### Prompt 13: Check Job Status
```
Check the status of job <job_id> using get_job_status
```

### Prompt 14: Submit Variant Effect Job
```
Submit a variant effect prediction job using submit_variant_effect_prediction with:
- variant: "chr1:1001000A>G"
- interval: "chr1:1000000-1002048"
- organism: "human"
- job_name: "test_variant_effects"
```

### Prompt 15: Get Job Results
```
Get the results of completed job <job_id> using get_job_result
```

### Prompt 16: View Job Logs
```
Show me the last 30 lines of logs for job <job_id> using get_job_log
```

### Prompt 17: List All Jobs
```
List all jobs with their current status using list_jobs
```

### Prompt 18: Submit Variant Scoring Job
```
Submit a variant scoring job using submit_variant_scoring with:
- variant: "chr1:1001000A>G"
- interval: "chr1:1000000-1002048"
- organism: "human"
- job_name: "test_variant_scoring"
```

## Batch Processing Tests

### Prompt 19: Submit Batch Sequence Analysis
```
Submit a batch sequence analysis job using submit_batch_sequence_analysis with:
- input_file: "examples/test_sequences.txt"
- organism: "human"
- job_name: "test_batch_sequences"
```

### Prompt 20: Submit Batch Variant Analysis
```
Submit a batch variant analysis using submit_batch_variant_analysis with:
- variants: ["chr1:1001000A>G", "chr1:1002000T>C"]
- intervals: ["chr1:1000000-1002048", "chr1:1001000-1003048"]
- analysis_type: "effects"
- organism: "human"
- job_name: "test_batch_variants"
```

### Prompt 21: Cancel Running Job
```
Cancel the running job <job_id> using cancel_job
```

## End-to-End Scenarios

### Scenario 1: Complete Variant Analysis Pipeline
```
I want to analyze a genetic variant chr1:1001000A>G:

1. First validate the variant format
2. Then predict its effects on the genomic interval chr1:1000000-1002048
3. Also score its pathogenicity
4. Finally, if the prediction suggests significant effects, submit a detailed analysis job

Walk me through each step and show the results.
```

### Scenario 2: DNA Sequence Analysis Workflow
```
I have a DNA sequence "ATGCGATCGTAGCTAGCGACGATCGATCGATCGATCGATCGATCGATCGATCGATCGAT":

1. First predict its genomic features quickly
2. If it looks interesting, submit a comprehensive analysis job
3. While that's running, check what organisms are supported for comparison
4. When the job completes, show me the detailed results

Execute this workflow step by step.
```

### Scenario 3: Batch Processing Pipeline
```
I want to process multiple sequences efficiently:

1. Submit a batch job for the sequences in examples/test_sequences.txt
2. Monitor the job progress until completion
3. Retrieve and summarize the results
4. Show me any errors or warnings from the processing

Guide me through this batch processing workflow.
```

### Scenario 4: Error Recovery and Debugging
```
Help me test error handling:

1. Submit a job with invalid parameters
2. Show me how to check the error logs
3. Cancel any stuck jobs
4. List all failed jobs and their error messages
5. Demonstrate proper input validation

Walk me through troubleshooting a problematic job submission.
```

### Scenario 5: Multi-Organism Comparison
```
Compare variant effects across organisms:

1. Analyze variant chr1:1001000A>G for human
2. Analyze the same variant for mouse
3. Compare the results and highlight differences
4. Suggest which analysis shows more significant effects

Perform this comparative analysis step by step.
```

## Performance and Stress Tests

### Prompt 22: Test Tool Response Times
```
Measure response times for each sync tool:
1. predict_dna_sequence
2. analyze_genomic_interval
3. predict_variant_effects
4. score_variant_pathogenicity
5. get_output_metadata

Run each tool and report how long each takes.
```

### Prompt 23: Test Job Queue Management
```
Test job queue by:
1. Submitting 3 jobs simultaneously
2. Checking status of all jobs
3. Canceling one job
4. Waiting for others to complete
5. Retrieving all results

Show the job management workflow.
```

### Prompt 24: Test Large Sequence Handling
```
Test with a longer DNA sequence (500+ bp):
- Use submit_dna_sequence_prediction for a sequence with 500 bases
- Monitor progress and completion
- Compare results with shorter sequence analysis
```

## Integration Tests

### Prompt 25: Test File I/O Integration
```
Test file input/output integration:
1. Use get_example_data to see available test files
2. Run analysis using an example file as input
3. Save results to a specific output file
4. Verify the output file was created correctly
```

### Prompt 26: Test Mock Mode Behavior
```
Verify mock mode is working correctly:
1. Check that mock mode is enabled
2. Run several tools and confirm they return mock data
3. Verify response times are fast (mock responses should be instant)
4. Check that job submissions work in mock mode
```

## Edge Cases and Error Conditions

### Prompt 27: Test Parameter Edge Cases
```
Test edge cases:
1. Empty sequence: sequence=""
2. Very long sequence: sequence with 10000+ characters
3. Special characters in job_name
4. Invalid organism name
5. Empty intervals list for batch processing

Test each edge case and document the behavior.
```

### Prompt 28: Test Concurrent Job Handling
```
Test concurrent job handling:
1. Submit 5 jobs in quick succession
2. Check if job queue handles them properly
3. Verify job IDs are unique
4. Monitor completion order
5. Ensure no race conditions in results
```

## Clean-up and Verification

### Prompt 29: Clean Job History
```
Clean up test artifacts:
1. List all jobs created during testing
2. Cancel any remaining running jobs
3. Check job directory for any leftover files
4. Verify no resource leaks
```

### Prompt 30: Final Integration Verification
```
Perform final verification:
1. List all available tools one more time
2. Run a quick test of each tool category
3. Verify error handling still works
4. Confirm server is responding normally
5. Generate a summary of all test results

Provide a final integration test report.
```

## Expected Response Patterns

### Successful Tool Response
```json
{
  "status": "success",
  "result": { ... },
  "metadata": { ... }
}
```

### Error Response
```json
{
  "status": "error",
  "error": "Description of the error"
}
```

### Job Submission Response
```json
{
  "status": "success",
  "job_id": "abc123...",
  "message": "Job submitted successfully"
}
```

### Job Status Response
```json
{
  "job_id": "abc123...",
  "status": "running|completed|failed|cancelled",
  "submitted_at": "timestamp",
  "completed_at": "timestamp",
  "progress": "percentage or description"
}
```