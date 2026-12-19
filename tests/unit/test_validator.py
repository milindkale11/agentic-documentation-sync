from pathlib import Path

import pytest

from docsync.generator import generate_markdown
from docsync.parser import parse_file, parse_source
from docsync.validator import (
    validate_documentation,
    validate_functions,
    validate_generated_documentation,
    validate_project,
)

VALID_SOURCE = '''def add(a: int, b: int) -> int:
    """Add two integers.

    Parameters:
        a: First integer.
        b: Second integer.

    Returns:
        Their sum.
    """
    return a + b
'''


def test_missing_docstring_fails_validation() -> None:
    functions = parse_source(
        "def undocumented() -> int:\n    return 1\n",
        filename="api.py",
        module="api",
    )

    result = validate_functions(functions)

    assert not result.is_valid
    assert result.exit_code == 1
    assert any(
        "undocumented is missing a docstring" in error for error in result.errors
    )


@pytest.mark.parametrize(
    ("source", "expected_error"),
    [
        (
            '''def example(value: int) -> str:
    """
    Parameters:
        value: Input value.

    Returns:
        Output value.
    """
''',
            "missing a summary",
        ),
        (
            '''def example(first: int, second: int) -> str:
    """Example.

    Parameters:
        first: First value.

    Returns:
        Output value.
    """
''',
            "missing parameter second",
        ),
        (
            '''def example(value: int) -> str:
    """Example.

    Parameters:
        value:

    Returns:
        Output value.
    """
''',
            "empty description",
        ),
        (
            '''def example(first: int, second: int) -> str:
    """Example.

    Parameters:
        second: Second value.
        first: First value.

    Returns:
        Output value.
    """
''',
            "out of signature order",
        ),
        (
            '''def example() -> str:
    """Example."""
''',
            "missing the Returns: section",
        ),
        (
            '''def example() -> str:
    """Example.

    Returns:
    """
''',
            "empty Returns: description",
        ),
        (
            '''def example() -> str:
    """Example.

    Returns:
        Output value.

    Parameters:
        ignored: Not expected.
    """
''',
            "headings are out of order",
        ),
        (
            '''def example() -> None:
    """Example.

    Returns:
        Nothing.
    """
''',
            "exact description 'No value is returned.'",
        ),
    ],
)
def test_docstring_contract_rejects_incomplete_cases(
    source: str,
    expected_error: str,
) -> None:
    functions = parse_source(source, filename="api.py", module="api")

    result = validate_functions(functions)

    assert not result.is_valid
    assert result.exit_code == 1
    assert any(expected_error in error for error in result.errors)


def test_valid_documentation_passes(tmp_path: Path) -> None:
    source_path = tmp_path / "api.py"
    source_path.write_text(VALID_SOURCE, encoding="utf-8")
    functions = parse_file(source_path, root=tmp_path)
    documentation_path = tmp_path / "docs" / "api.md"
    documentation_path.parent.mkdir()
    documentation_path.write_text(generate_markdown(functions), encoding="utf-8")

    result = validate_project(
        [source_path],
        documentation_path,
        root=tmp_path,
    )

    assert result.is_valid
    assert result.exit_code == 0
    assert result.errors == ()


def test_outdated_documentation_fails_with_actionable_error(tmp_path: Path) -> None:
    source_path = tmp_path / "api.py"
    source_path.write_text(VALID_SOURCE, encoding="utf-8")
    documentation_path = tmp_path / "api.md"
    documentation_path.write_text("Old API documentation.\n", encoding="utf-8")

    result = validate_project([source_path], documentation_path, root=tmp_path)

    assert not result.is_valid
    assert result.exit_code != 0
    assert "documentation is outdated" in result.errors[0]
    assert "regenerate and commit" in result.errors[0]


def test_empty_source_is_valid_when_empty_reference_is_committed(
    tmp_path: Path,
) -> None:
    source_path = tmp_path / "empty.py"
    source_path.write_text("# no public functions\n", encoding="utf-8")
    documentation_path = tmp_path / "api.md"
    documentation_path.write_text(
        generate_markdown(()),
        encoding="utf-8",
    )

    result = validate_project([source_path], documentation_path, root=tmp_path)

    assert result.is_valid


def test_empty_python_file_is_valid_when_empty_reference_is_committed(
    tmp_path: Path,
) -> None:
    source_path = tmp_path / "empty.py"
    source_path.write_text("", encoding="utf-8")
    documentation_path = tmp_path / "api.md"
    documentation_path.write_text(generate_markdown(()), encoding="utf-8")

    result = validate_project([source_path], documentation_path, root=tmp_path)

    assert result.is_valid


def test_invalid_python_syntax_fails_validation(tmp_path: Path) -> None:
    source_path = tmp_path / "broken.py"
    source_path.write_text("def unfinished(:\n", encoding="utf-8")
    documentation_path = tmp_path / "api.md"

    result = validate_project([source_path], documentation_path, root=tmp_path)

    assert not result.is_valid
    assert result.exit_code == 1
    assert "broken.py:1" in result.errors[0]
    assert "cannot parse Python source" in result.errors[0]


def test_missing_generated_documentation_fails(tmp_path: Path) -> None:
    result = validate_generated_documentation("expected\n", tmp_path / "api.md")

    assert not result.is_valid
    assert result.exit_code == 1
    assert "generated documentation is missing" in result.errors[0]


def test_validate_documentation_alias(tmp_path: Path) -> None:
    source_path = tmp_path / "empty.py"
    source_path.write_text("", encoding="utf-8")
    documentation_path = tmp_path / "api.md"
    documentation_path.write_text(generate_markdown(()), encoding="utf-8")

    result = validate_documentation(
        [source_path],
        documentation_path,
        root=tmp_path,
    )

    assert result.is_valid
