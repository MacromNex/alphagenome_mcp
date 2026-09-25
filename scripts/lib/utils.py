"""
General utilities for MCP scripts.

Common helper functions extracted from use case scripts.
"""

import os
import sys
from typing import Dict, Any, Optional, List

from file_io import write_output


def get_api_key(provided_key: Optional[str] = None) -> str:
    """
    Get AlphaGenome API key from argument or environment.

    Extracted from multiple use case scripts.

    Args:
        provided_key: API key provided as argument

    Returns:
        API key string

    Raises:
        ValueError: If no API key is available and not in mock mode
    """
    # Check if using mock mode first
    use_mock = os.getenv('ALPHAGENOME_USE_MOCK', '').lower() == 'true'

    if use_mock:
        return "mock_key"  # Dummy key for mock mode

    if provided_key:
        return provided_key

    # Try to get from environment
    api_key = os.getenv('ALPHAGENOME_API_KEY')
    if api_key:
        return api_key

    raise ValueError("API key required. Set ALPHAGENOME_API_KEY environment variable or use --api-key")


def handle_error(error: Exception, script_name: str) -> Dict[str, Any]:
    """
    Create standardized error response.

    Extracted from multiple use case scripts.

    Args:
        error: Exception that occurred
        script_name: Name of the script where error occurred

    Returns:
        Dictionary with error information
    """
    return {
        "success": False,
        "error": str(error),
        "type": type(error).__name__,
        "script": script_name
    }


def add_metadata(result: Dict[str, Any], script_name: str, **kwargs) -> Dict[str, Any]:
    """
    Add metadata to result dictionary.

    Extracted from multiple use case scripts.

    Args:
        result: Original result dictionary
        script_name: Name of the script
        **kwargs: Additional metadata fields

    Returns:
        Result dictionary with metadata added
    """
    if 'metadata' not in result:
        result['metadata'] = {}

    result['metadata'].update({
        'script': script_name,
        **kwargs
    })

    return result


def report_failure(result: Dict[str, Any], output_file: Optional[str] = None,
                   pretty: bool = False) -> None:
    """Emit a failed result consistently, whichever way it was produced.

    If an output path was requested, the error payload is persisted there and
    a short marker is printed to stderr; otherwise the payload goes to stdout.

    Both the "call returned success=False" path and the unexpected-exception
    path go through here so they cannot drift apart again -- previously the
    exception path printed to stdout only, never wrote the requested output
    file and never emitted the failure marker.
    """
    if output_file:
        try:
            write_output(result, output_file, pretty)
        except Exception as write_exc:  # reporting must never mask the real error
            print(f"⚠️  Could not write error payload to {output_file}: {write_exc}",
                  file=sys.stderr)
        print(f"❌ Failed: {output_file} — {result.get('error', 'unknown error')}",
              file=sys.stderr)
    else:
        write_output(result, pretty=pretty)


def check_mock_mode() -> bool:
    """
    Check if we're running in mock mode.

    Returns:
        True if mock mode is enabled
    """
    return os.getenv('ALPHAGENOME_USE_MOCK', '').lower() == 'true'


def get_script_dir() -> str:
    """
    Get the directory containing the current script.

    Returns:
        Absolute path to script directory
    """
    return os.path.dirname(os.path.abspath(sys.argv[0]))


def get_project_root() -> str:
    """
    Get the project root directory.

    Returns:
        Absolute path to project root
    """
    script_dir = get_script_dir()
    if script_dir.endswith('/scripts'):
        return os.path.dirname(script_dir)
    else:
        return script_dir


# Organisms supported by the API. Mirrors configs/default_config.json and the
# supported_organisms block returned by the server's get_supported_organisms tool.
SUPPORTED_ORGANISMS = ("human", "mouse", "fly")


def validate_organism(organism: Optional[str]) -> str:
    """Validate an organism name and return its canonical form.

    Raises:
        ValueError: if the organism is not one of SUPPORTED_ORGANISMS. Callers
            used to pass unknown names straight through to the client, which
            happily returned a successful-looking result for an organism the
            API does not support at all.
    """
    if organism is None:
        return SUPPORTED_ORGANISMS[0]

    normalized = str(organism).strip().lower()
    if normalized not in SUPPORTED_ORGANISMS:
        raise ValueError(
            f"Unsupported organism: {organism!r}. "
            f"Supported organisms: {list(SUPPORTED_ORGANISMS)}")

    return normalized


# Canonical output types supported by the API. Order is meaningful: it is the
# order in which the client emits the corresponding prediction blocks.
VALID_OUTPUT_TYPES = ("atac", "cage", "dnase", "histone_marks", "gene_expression")


def resolve_requested_output_types(output_types: Optional[List[str]],
                                   all_outputs: bool = False):
    """Decide which output types to request, and how to label that choice.

    Returns:
        Tuple ``(types_to_request, label)``:

        * ``--all-outputs``            -> ``(all five types, "all")``
        * explicit ``--output-types``  -> ``(validated list, that list)``
        * neither flag given           -> ``(None, "default")``

    ``None`` means "let the client use its documented default set", so it must
    not be reported as ``"all"`` -- conflating the two is what made
    ``output_types_requested`` lie about what was actually computed.
    """
    if all_outputs:
        return list(VALID_OUTPUT_TYPES), "all"

    validated = validate_output_types(output_types)
    return validated, (validated or "default")


def validate_output_types(output_types: Optional[List[str]]) -> Optional[List[str]]:
    """
    Validate and normalize output types.

    Args:
        output_types: List of output types to validate

    Returns:
        Validated output types or None

    Raises:
        ValueError: If invalid output types are provided
    """
    if output_types is None:
        return None

    valid_output_types = set(VALID_OUTPUT_TYPES)
    normalized_types = [ot.lower() for ot in output_types]

    invalid_types = set(normalized_types) - valid_output_types
    if invalid_types:
        raise ValueError(f"Invalid output types: {invalid_types}. Valid types: {valid_output_types}")

    return normalized_types


def calculate_gc_content(sequence: str) -> float:
    """
    Calculate GC content of DNA sequence.

    Args:
        sequence: DNA sequence string

    Returns:
        GC content as percentage (0-100)
    """
    if not sequence:
        return 0.0

    gc_count = sequence.upper().count('G') + sequence.upper().count('C')
    return (gc_count / len(sequence)) * 100.0


def create_sequence_metadata(sequence: str, organism: str = "human",
                           output_types_requested: Optional[Any] = None) -> Dict[str, Any]:
    """
    Create metadata for sequence analysis.

    Args:
        sequence: DNA sequence
        organism: Target organism
        output_types_requested: Label describing the request -- one of "all",
            "default", or the explicit list of requested output types

    Returns:
        Metadata dictionary
    """
    return {
        'sequence_length': len(sequence),
        'gc_content': round(calculate_gc_content(sequence), 2),
        'organism': organism,
        'output_types_requested': output_types_requested or 'default'
    }