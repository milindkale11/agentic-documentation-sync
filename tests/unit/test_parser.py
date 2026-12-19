from pathlib import Path

import pytest

from docsync.parser import (
    ParserError,
    parse_file,
    parse_python_file,
    parse_source,
)


def test_parse_source_extracts_public_function_metadata() -> None:
    source = '''
def greet(name: str, count: int = 1) -> str:
    """Greet a person.

    Parameters:
        name: Person to greet.
        count: Number of greetings.

    Returns:
        A greeting.
    """
    return name

def _private() -> None:
    """Not public."""
'''

    functions = parse_source(source, filename="api.py", module="api")

    assert len(functions) == 1
    function = functions[0]
    assert function.name == "greet"
    assert function.qualified_name == "greet"
    assert function.module == "api"
    assert function.line == 2
    assert function.return_annotation == "str"
    assert function.docstring and function.docstring.startswith("Greet a person.")
    assert [
        (item.name, item.kind, item.annotation) for item in function.parameters
    ] == [
        ("name", "positional_or_keyword", "str"),
        ("count", "positional_or_keyword", "int"),
    ]


def test_parse_source_extracts_parameter_kinds() -> None:
    source = """
def process(value: int, /, *items: str, enabled: bool, **options: bool) -> None:
    \"\"\"Process values.

    Returns:
        No value is returned.
    \"\"\"
"""

    function = parse_source(source, filename="api.py", module="api")[0]

    assert [(item.name, item.kind) for item in function.parameters] == [
        ("value", "positional_only"),
        ("items", "var_positional"),
        ("enabled", "keyword_only"),
        ("options", "var_keyword"),
    ]
    assert function.return_annotation == "None"


def test_parse_source_includes_public_class_methods_and_init() -> None:
    source = """
class Service:
    def run(self, count: int) -> None:
        \"\"\"Run the service.\"\"\"

    def __init__(self, name: str) -> None:
        \"\"\"Initialize the service.\"\"\"

    def _private(self) -> None:
        \"\"\"Private helper.\"\"\"

class _Private:
    def hidden(self) -> None:
        \"\"\"Hidden method.\"\"\"

def helper() -> str:
    \"\"\"Public module function.\"\"\"
"""

    functions = parse_source(source, filename="service.py", module="service")

    assert [item.qualified_name for item in functions] == [
        "Service.run",
        "Service.__init__",
        "helper",
    ]


def test_parse_source_excludes_nested_functions() -> None:
    source = """
def outer() -> None:
    def inner() -> None:
        pass
"""

    functions = parse_source(source, filename="api.py", module="api")

    assert [item.qualified_name for item in functions] == ["outer"]


def test_parse_source_reports_syntax_errors() -> None:
    with pytest.raises(ParserError, match=r"broken\.py:1.*cannot parse Python source"):
        parse_source("def broken(:\n", filename="broken.py")


def test_parse_empty_source_returns_no_functions() -> None:
    assert parse_source("", filename="empty.py") == ()


def test_parse_source_preserves_absent_return_annotation() -> None:
    functions = parse_source(
        'def execute():\n    """Execute the operation."""\n',
        filename="api.py",
        module="api",
    )

    assert len(functions) == 1
    assert functions[0].return_annotation is None


def test_parse_file_reads_source(tmp_path: Path) -> None:
    source_path = tmp_path / "api.py"
    source_path.write_text(
        'def status() -> bool:\n    """Return status."""\n',
        encoding="utf-8",
    )

    functions = parse_file(source_path, root=tmp_path)

    assert len(functions) == 1
    assert functions[0].qualified_name == "status"
    assert functions[0].module == "api"


def test_parse_python_file_alias(tmp_path: Path) -> None:
    source_path = tmp_path / "api.py"
    source_path.write_text(
        'def status() -> bool:\n    """Return status."""\n',
        encoding="utf-8",
    )

    functions = parse_python_file(source_path, root=tmp_path)

    assert [item.name for item in functions] == ["status"]


def test_parse_sample_api_extracts_public_function_metadata() -> None:
    sample_path = Path(__file__).parents[2] / "examples" / "sample_api.py"

    functions = parse_file(sample_path)

    assert [item.name for item in functions] == ["add", "multiply", "subtract"]
    assert [item.return_annotation for item in functions] == ["int", "int", "int"]
    assert [
        [(parameter.name, parameter.annotation) for parameter in item.parameters]
        for item in functions
    ] == [
        [("a", "int"), ("b", "int")],
        [("a", "int"), ("b", "int")],
        [("a", "int"), ("b", "int")],
    ]
    assert functions[0].docstring.startswith("Add two integers.")
    assert functions[1].docstring.startswith("Multiply two integers.")
    assert functions[2].docstring.startswith(
        "Return the difference between two integers."
    )


def test_parse_file_reports_missing_file() -> None:
    with pytest.raises(ParserError, match="cannot read source file"):
        parse_file("missing.py")
