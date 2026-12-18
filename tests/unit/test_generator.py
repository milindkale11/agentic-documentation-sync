from pathlib import Path

from docsync.generator import (
    generate_documentation,
    generate_markdown,
    write_documentation,
)
from docsync.parser import parse_file, parse_source


def test_generate_markdown_for_sample_api() -> None:
    root = Path(__file__).parents[2]
    functions = parse_file(root / "examples" / "sample_api.py", root=root)

    markdown = generate_markdown(functions)

    assert markdown.startswith("# API Documentation\n")
    assert "## Module: `examples.sample_api`" in markdown
    assert "## add" in markdown
    assert "add(a: int, b: int) -> int" in markdown
    assert "- `a` (`positional_or_keyword`): `int`" in markdown
    assert "- `b` (`positional_or_keyword`): `int`" in markdown
    assert "`int`" in markdown
    assert "Add two integers." in markdown
    assert "First integer." in markdown
    assert "Their sum." in markdown
    assert "## multiply" in markdown
    assert "multiply(a: int, b: int) -> int" in markdown
    assert "Multiply two integers." in markdown
    assert "## subtract" in markdown
    assert "subtract(a: int, b: int) -> int" in markdown
    assert "Return the difference between two integers." in markdown


def test_generate_markdown_escapes_html_in_full_docstring() -> None:
    functions = parse_source(
        '''def example() -> str:
    """Describe the example.

    Returns:
        <script>alert("unsafe")</script>
    """
    return "example"
'''
    )

    markdown = generate_markdown(functions)

    assert '&lt;script&gt;alert("unsafe")&lt;/script&gt;' in markdown


def test_generate_markdown_sorts_functions_consistently() -> None:
    root = Path(__file__).parents[2]
    functions = parse_file(root / "examples" / "sample_api.py", root=root)

    first = generate_markdown(reversed(functions))
    second = generate_markdown(functions)

    assert first == second
    assert first.index("## add") < first.index("## multiply")


def test_generate_documentation_alias() -> None:
    root = Path(__file__).parents[2]
    functions = parse_file(root / "examples" / "sample_api.py", root=root)

    assert generate_documentation(functions) == generate_markdown(functions)


def test_generate_markdown_for_empty_api_is_stable() -> None:
    expected = "# API Documentation\n\nNo public API documentation available.\n"

    assert generate_markdown(()) == expected
    assert generate_markdown(()) == generate_markdown(())


def test_write_documentation_creates_utf8_markdown(tmp_path: Path) -> None:
    root = Path(__file__).parents[2]
    functions = parse_file(root / "examples" / "sample_api.py", root=root)
    output = tmp_path / "nested" / "api.md"

    written = write_documentation(functions, output)

    assert written == output
    assert output.read_text(encoding="utf-8").startswith("# API Documentation")
