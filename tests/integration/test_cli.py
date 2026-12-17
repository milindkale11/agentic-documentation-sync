from pathlib import Path

from docsync.cli import main
from docsync.generator import generate_markdown
from docsync.parser import parse_file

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


def _create_project(tmp_path: Path) -> tuple[Path, Path]:
    source_directory = tmp_path / "source"
    source_directory.mkdir()
    source_path = source_directory / "api.py"
    source_path.write_text(VALID_SOURCE, encoding="utf-8")
    output_path = tmp_path / "docs" / "api.md"
    output_path.parent.mkdir()
    functions = parse_file(source_path, root=source_directory)
    output_path.write_text(generate_markdown(functions), encoding="utf-8")
    return source_directory, output_path


def test_generate_command_writes_documentation_to_configured_path(
    tmp_path: Path, capsys
) -> None:
    source_directory = tmp_path / "source"
    source_directory.mkdir()
    (source_directory / "api.py").write_text(VALID_SOURCE, encoding="utf-8")
    output_path = tmp_path / "generated" / "reference.md"

    exit_code = main(
        [
            "generate",
            "--source",
            str(source_directory),
            "--output",
            str(output_path),
        ]
    )

    assert exit_code == 0
    assert output_path.exists()
    assert "add(a: int, b: int) -> int" in output_path.read_text(encoding="utf-8")
    assert "Generated API documentation" in capsys.readouterr().out


def test_source_change_and_regeneration_refresh_documentation(
    tmp_path: Path,
) -> None:
    source_directory, output_path = _create_project(tmp_path)
    source_path = source_directory / "api.py"
    source_path.write_text(
        '''def total(a: int, b: int) -> int:
    """Calculate a total.

    Parameters:
        a: First value.
        b: Second value.

    Returns:
        The total.
    """
    return a + b
''',
        encoding="utf-8",
    )

    generate_exit_code = main(
        ["generate", "--source", str(source_directory), "--output", str(output_path)]
    )
    check_exit_code = main(
        ["check", "--source", str(source_directory), "--output", str(output_path)]
    )
    generated = output_path.read_text(encoding="utf-8")

    assert generate_exit_code == 0
    assert check_exit_code == 0
    assert "total(a: int, b: int) -> int" in generated
    assert "add(a: int, b: int) -> int" not in generated


def test_check_command_passes_without_modifying_any_files(
    tmp_path: Path, capsys
) -> None:
    source_directory, output_path = _create_project(tmp_path)
    before = {
        path.relative_to(tmp_path): path.read_bytes()
        for path in tmp_path.rglob("*")
        if path.is_file()
    }

    exit_code = main(
        [
            "check",
            "--source-dir",
            str(source_directory),
            "--output-file",
            str(output_path),
        ]
    )

    after = {
        path.relative_to(tmp_path): path.read_bytes()
        for path in tmp_path.rglob("*")
        if path.is_file()
    }
    assert exit_code == 0
    assert after == before
    assert "Documentation validation passed." in capsys.readouterr().out


def test_check_command_fails_for_outdated_output(tmp_path: Path, capsys) -> None:
    source_directory, output_path = _create_project(tmp_path)
    output_path.write_text("# stale\n", encoding="utf-8")

    exit_code = main(
        ["check", "--source", str(source_directory), "--output", str(output_path)]
    )

    captured = capsys.readouterr()
    assert exit_code != 0
    assert "documentation is outdated" in captured.err
    assert "regenerate and commit" in captured.err


def test_source_change_without_regeneration_fails_check(tmp_path: Path, capsys) -> None:
    source_directory, output_path = _create_project(tmp_path)
    source_path = source_directory / "api.py"
    source_path.write_text(
        VALID_SOURCE.replace("def add(", "def sum_values("),
        encoding="utf-8",
    )

    exit_code = main(
        ["check", "--source", str(source_directory), "--output", str(output_path)]
    )

    captured = capsys.readouterr()
    assert exit_code == 1
    assert "documentation is outdated" in captured.err


def test_generate_command_fails_for_missing_docstring(tmp_path: Path, capsys) -> None:
    source_directory = tmp_path / "source"
    source_directory.mkdir()
    (source_directory / "api.py").write_text(
        "def undocumented() -> int:\n    return 1\n",
        encoding="utf-8",
    )

    exit_code = main(
        [
            "generate",
            "--source",
            str(source_directory),
            "--output",
            str(tmp_path / "api.md"),
        ]
    )

    assert exit_code == 1
    assert "missing a docstring" in capsys.readouterr().err
    assert not (tmp_path / "api.md").exists()


def test_check_command_reports_invalid_python_syntax(tmp_path: Path, capsys) -> None:
    source_directory = tmp_path / "source"
    source_directory.mkdir()
    (source_directory / "broken.py").write_text("def unfinished(:\n", encoding="utf-8")

    exit_code = main(
        [
            "check",
            "--source",
            str(source_directory),
            "--output",
            str(tmp_path / "api.md"),
        ]
    )

    assert exit_code == 1
    assert "cannot parse Python source" in capsys.readouterr().err


def test_generate_command_reports_missing_source_directory(
    tmp_path: Path, capsys
) -> None:
    exit_code = main(
        [
            "generate",
            "--source",
            str(tmp_path / "missing"),
            "--output",
            str(tmp_path / "api.md"),
        ]
    )

    assert exit_code == 1
    assert "source directory does not exist" in capsys.readouterr().err


def test_generate_command_reports_source_traversal_errors(
    tmp_path: Path,
    monkeypatch,
    capsys,
) -> None:
    source_directory = tmp_path / "source"
    source_directory.mkdir()
    output_path = tmp_path / "api.md"

    def fail_on_walk(directory, *, followlinks, onerror):
        onerror(PermissionError("cannot scan source directory"))
        return iter(())

    monkeypatch.setattr("docsync.cli.os.walk", fail_on_walk)

    exit_code = main(
        [
            "generate",
            "--source",
            str(source_directory),
            "--output",
            str(output_path),
        ]
    )

    assert exit_code == 1
    assert "cannot scan source directory" in capsys.readouterr().err
    assert not output_path.exists()


def test_check_fails_when_public_function_has_no_docstring(
    tmp_path: Path, capsys
) -> None:
    source_directory = tmp_path / "source"
    source_directory.mkdir()
    (source_directory / "api.py").write_text(
        "def undocumented() -> int:\n    return 1\n",
        encoding="utf-8",
    )
    output_path = tmp_path / "docs" / "api.md"

    exit_code = main(
        ["check", "--source", str(source_directory), "--output", str(output_path)]
    )

    captured = capsys.readouterr()
    assert exit_code == 1
    assert "undocumented is missing a docstring" in captured.err
    assert not output_path.exists()


def test_multiple_python_files_are_processed_recursively(
    tmp_path: Path,
) -> None:
    source_directory = tmp_path / "source"
    package_directory = source_directory / "package"
    package_directory.mkdir(parents=True)
    (source_directory / "first.py").write_text(
        '''def first() -> str:
    """Return the first value.

    Returns:
        First value.
    """
    return "first"
''',
        encoding="utf-8",
    )
    (package_directory / "second.py").write_text(
        '''def second() -> str:
    """Return the second value.

    Returns:
        Second value.
    """
    return "second"
''',
        encoding="utf-8",
    )
    output_path = tmp_path / "docs" / "api.md"

    generate_exit_code = main(
        ["generate", "--source", str(source_directory), "--output", str(output_path)]
    )
    check_exit_code = main(
        ["check", "--source", str(source_directory), "--output", str(output_path)]
    )
    generated = output_path.read_text(encoding="utf-8")

    assert generate_exit_code == 0
    assert check_exit_code == 0
    assert "## Module: `first`" in generated
    assert "## Module: `package.second`" in generated
    assert "## first" in generated
    assert "## second" in generated


def test_default_commands_scan_repository_root_and_write_api_markdown(
    tmp_path: Path,
    monkeypatch,
) -> None:
    source_directory = tmp_path / "src"
    source_directory.mkdir()
    source_path = source_directory / "public_api.py"
    source = '''def greet(name: str) -> str:
    """Greet a person.

    Parameters:
        name: Person to greet.

    Returns:
        A greeting.
    """
    return f"Hello, {name}"
'''
    source_path.write_text(source, encoding="utf-8")
    excluded_tests = tmp_path / "tests"
    excluded_tests.mkdir()
    (excluded_tests / "not_api.py").write_text(
        "def undocumented_test():\n    return None\n",
        encoding="utf-8",
    )
    excluded_virtualenv = tmp_path / ".venv"
    excluded_virtualenv.mkdir()
    (excluded_virtualenv / "not_api.py").write_text(
        "def undocumented_venv():\n    return None\n",
        encoding="utf-8",
    )
    monkeypatch.chdir(tmp_path)

    generate_exit_code = main(["generate"])
    documentation_path = tmp_path / "docs" / "API.md"
    generated = documentation_path.read_text(encoding="utf-8")
    check_exit_code = main(["check"])

    assert generate_exit_code == 0
    assert check_exit_code == 0
    assert "## Module: `src.public_api`" in generated
    assert "Person to greet." in generated
    assert "A greeting." in generated
    assert "undocumented_test" not in generated
    assert "undocumented_venv" not in generated
    assert source_path.read_text(encoding="utf-8") == source
