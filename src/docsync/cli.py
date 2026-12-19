"""Command-line interface for generating and checking API documentation."""

from __future__ import annotations

import argparse
import os
import sys
from collections.abc import Sequence
from pathlib import Path

from docsync.generator import write_documentation
from docsync.parser import FunctionMetadata, ParserError, parse_file
from docsync.validator import (
    validate_functions,
    validate_project,
)

DEFAULT_SOURCE = Path(".")
DEFAULT_OUTPUT = Path("docs/API.md")
EXCLUDED_DIRECTORIES = {
    ".git",
    ".nox",
    ".pytest_cache",
    ".tox",
    ".venv",
    "ENV",
    "__pycache__",
    "build",
    "dist",
    "env",
    "env.bak",
    "site-packages",
    "tests",
    "venv",
    "venv.bak",
}


def _add_path_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--source",
        "--source-dir",
        dest="source",
        type=Path,
        default=DEFAULT_SOURCE,
        help=f"Python source directory to scan (default: {DEFAULT_SOURCE})",
    )
    parser.add_argument(
        "--output",
        "--output-file",
        dest="output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help=f"Markdown documentation file (default: {DEFAULT_OUTPUT})",
    )


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="docsync",
        description="Generate or validate Markdown API documentation.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    generate_parser = commands.add_parser(
        "generate",
        help="Generate API documentation from Python source.",
        description="Parse public APIs and write generated Markdown documentation.",
    )
    _add_path_arguments(generate_parser)

    check_parser = commands.add_parser(
        "check",
        help="Check docstrings and compare generated documentation.",
        description=(
            "Regenerate expected documentation in memory and compare it with "
            "the committed output without modifying files."
        ),
    )
    _add_path_arguments(check_parser)
    return parser


def _raise_walk_error(error: OSError) -> None:
    raise error


def _source_files(source_directory: Path) -> list[Path]:
    if not source_directory.exists():
        raise OSError(f"source directory does not exist: {source_directory}")
    if not source_directory.is_dir():
        raise OSError(f"source path is not a directory: {source_directory}")

    files: list[Path] = []
    for directory, directory_names, file_names in os.walk(
        source_directory,
        followlinks=False,
        onerror=_raise_walk_error,
    ):
        current = Path(directory)
        directory_names[:] = [
            name
            for name in directory_names
            if name not in EXCLUDED_DIRECTORIES and not (current / name).is_symlink()
        ]
        files.extend(
            current / name
            for name in file_names
            if name.endswith(".py") and not (current / name).is_symlink()
        )
    return sorted(files)


def _parse_files(
    source_files: Sequence[Path],
    source_directory: Path,
) -> tuple[FunctionMetadata, ...]:
    functions: list[FunctionMetadata] = []
    for source_file in source_files:
        functions.extend(parse_file(source_file, root=source_directory))
    return tuple(functions)


def _report_errors(errors: Sequence[str]) -> int:
    print("Documentation validation failed:", file=sys.stderr)
    for error in errors:
        print(f"- {error}", file=sys.stderr)
    return 1


def _run_generate(source_directory: Path, output_path: Path) -> int:
    source_files = _source_files(source_directory)
    functions = _parse_files(source_files, source_directory)
    completeness = validate_functions(functions)
    if not completeness.is_valid:
        return _report_errors(completeness.errors)

    written_path = write_documentation(functions, output_path)
    print(f"Generated API documentation: {written_path}")
    return 0


def _run_check(source_directory: Path, output_path: Path) -> int:
    source_files = _source_files(source_directory)
    result = validate_project(
        source_files,
        output_path,
        root=source_directory,
    )
    if not result.is_valid:
        return _report_errors(result.errors)

    print("Documentation validation passed.")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return a process-compatible status code.

    Parameters:
        argv: Optional command-line arguments to parse.

    Returns:
        The process-compatible exit status.
    """

    parser = _build_parser()
    arguments = parser.parse_args(argv)
    source_directory = arguments.source.resolve()
    output_path = arguments.output.resolve()

    try:
        if arguments.command == "generate":
            return _run_generate(source_directory, output_path)
        return _run_check(source_directory, output_path)
    except (OSError, ParserError) as error:
        print(f"Documentation sync failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
