"""Validate API docstrings and generated Markdown documentation."""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

from docsync.generator import generate_markdown
from docsync.parser import FunctionMetadata, ParserError, parse_file


@dataclass(frozen=True)
class ValidationResult:
    """Validation diagnostics and process status."""

    errors: tuple[str, ...] = ()

    @property
    def is_valid(self) -> bool:
        """Report whether validation succeeded.

        Parameters:
            self: This validation result.

        Returns:
            Whether the result contains no errors.
        """

        return not self.errors

    @property
    def exit_code(self) -> int:
        """Return a process-compatible status code.

        Parameters:
            self: This validation result.

        Returns:
            Zero for success or one when validation failed.
        """

        return 0 if self.is_valid else 1


def _function_docstring_issues(function: FunctionMetadata) -> list[str]:
    location = f"{function.module}:{function.line}"
    docstring = function.docstring.strip() if function.docstring else ""
    if not docstring:
        return [f"{location}: {function.qualified_name} is missing a docstring"]

    issues: list[str] = []
    summary = docstring.split("\n\n", 1)[0].strip()
    if not summary or summary.startswith(("Parameters:", "Returns:")):
        issues.append(
            f"{location}: {function.qualified_name} docstring is missing a summary"
        )

    lines = [line.strip() for line in docstring.splitlines()]
    parameter_heading = next(
        (index for index, line in enumerate(lines) if line == "Parameters:"),
        None,
    )
    returns_heading = next(
        (index for index, line in enumerate(lines) if line == "Returns:"),
        None,
    )

    if (
        parameter_heading is not None
        and returns_heading is not None
        and parameter_heading > returns_heading
    ):
        issues.append(
            f"{location}: {function.qualified_name} docstring headings are out of order"
        )

    if function.parameters:
        if parameter_heading is None:
            issues.append(
                f"{location}: {function.qualified_name} docstring is missing "
                "the Parameters: section"
            )
        else:
            entries: list[tuple[str, str]] = []
            for line in lines[parameter_heading + 1 :]:
                if line in {"Parameters:", "Returns:"}:
                    break
                if ":" in line:
                    name, description = line.split(":", 1)
                    entries.append((name.strip(), description.strip()))

            expected_names = [parameter.name for parameter in function.parameters]
            actual_names = [name for name, _ in entries]
            for name in expected_names:
                matching = [
                    description
                    for entry_name, description in entries
                    if entry_name == name
                ]
                if not matching:
                    issues.append(
                        f"{location}: {function.qualified_name} docstring is "
                        f"missing parameter {name}"
                    )
                elif not matching[0]:
                    issues.append(
                        f"{location}: {function.qualified_name} parameter "
                        f"{name} has an empty description"
                    )
            if actual_names != expected_names:
                issues.append(
                    f"{location}: {function.qualified_name} parameter entries "
                    "are missing, duplicated, or out of signature order"
                )

    if returns_heading is None:
        issues.append(
            f"{location}: {function.qualified_name} docstring is missing "
            "the Returns: section"
        )
    else:
        return_lines = lines[returns_heading + 1 :]
        boundary = next(
            (
                index
                for index, line in enumerate(return_lines)
                if line in {"Parameters:", "Returns:"}
            ),
            len(return_lines),
        )
        description = " ".join(line for line in return_lines[:boundary] if line).strip()
        if not description:
            issues.append(
                f"{location}: {function.qualified_name} docstring has an empty "
                "Returns: description"
            )
        elif (
            function.return_annotation == "None"
            and description != "No value is returned."
        ):
            issues.append(
                f"{location}: {function.qualified_name} annotated as returning "
                "None must use the exact description 'No value is returned.'"
            )

    return issues


def validate_functions(functions: Iterable[FunctionMetadata]) -> ValidationResult:
    """Validate the agreed docstring contract for public function metadata.

    Parameters:
        functions: Public function metadata to validate.

    Returns:
        Validation errors, if any.
    """

    errors = tuple(
        issue
        for function in functions
        for issue in _function_docstring_issues(function)
    )
    return ValidationResult(errors)


def validate_generated_documentation(
    expected_markdown: str,
    documentation_path: str | Path,
) -> ValidationResult:
    """Compare generated Markdown with the committed documentation file.

    Parameters:
        expected_markdown: Freshly generated Markdown content.
        documentation_path: Path to the committed Markdown document.

    Returns:
        Validation errors, if any.
    """

    path = Path(documentation_path)
    try:
        actual = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return ValidationResult(
            (f"{path}: generated documentation is missing; generate and commit it",)
        )
    except (OSError, UnicodeDecodeError) as error:
        return ValidationResult((f"{path}: cannot read documentation: {error}",))

    if actual != expected_markdown:
        return ValidationResult(
            (
                f"{path}: documentation is outdated; regenerate and commit the "
                "updated Markdown",
            )
        )
    return ValidationResult()


def validate_project(
    source_files: Sequence[str | Path],
    documentation_path: str | Path,
    *,
    root: str | Path | None = None,
) -> ValidationResult:
    """Parse sources, validate docstrings, and compare generated Markdown.

    Parameters:
        source_files: Python source files to process.
        documentation_path: Path to the committed Markdown document.
        root: Optional source root for relative module names.

    Returns:
        Validation errors, if any.
    """

    root_path = Path(root) if root is not None else None
    functions: list[FunctionMetadata] = []
    errors: list[str] = []

    for source_file in source_files:
        try:
            functions.extend(parse_file(source_file, root=root_path))
        except ParserError as error:
            errors.append(str(error))

    if errors:
        return ValidationResult(tuple(errors))

    completeness = validate_functions(functions)
    if not completeness.is_valid:
        return completeness

    expected_markdown = generate_markdown(functions)
    return validate_generated_documentation(expected_markdown, documentation_path)


def validate_documentation(
    source_files: Sequence[str | Path],
    documentation_path: str | Path,
    *,
    root: str | Path | None = None,
) -> ValidationResult:
    """Parse sources, validate docstrings, and compare generated Markdown.

    Parameters:
        source_files: Python source files to process.
        documentation_path: Path to the committed Markdown document.
        root: Optional source root for relative module names.

    Returns:
        Validation errors, if any.
    """

    return validate_project(source_files, documentation_path, root=root)
