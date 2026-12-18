"""Automated Documentation Sync package."""

from docsync.generator import (
    generate_documentation,
    generate_markdown,
    write_documentation,
)
from docsync.parser import (
    FunctionMetadata,
    ParameterMetadata,
    ParserError,
    parse_file,
    parse_python_file,
    parse_source,
)
from docsync.validator import (
    ValidationResult,
    validate_documentation,
    validate_functions,
    validate_generated_documentation,
    validate_project,
)

__all__ = [
    "FunctionMetadata",
    "ParameterMetadata",
    "ParserError",
    "parse_file",
    "parse_python_file",
    "parse_source",
    "generate_documentation",
    "generate_markdown",
    "write_documentation",
    "ValidationResult",
    "validate_documentation",
    "validate_functions",
    "validate_generated_documentation",
    "validate_project",
]
