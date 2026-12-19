"""Python source parser for extracting public API metadata from Python files."""

from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path


class ParserError(Exception):
    """Raised when source code cannot be read or parsed."""


@dataclass(frozen=True)
class ParameterMetadata:
    """Structured metadata for one function parameter."""

    name: str
    kind: str
    annotation: str | None


@dataclass(frozen=True)
class FunctionMetadata:
    """Structured metadata for one public function or method."""

    name: str
    qualified_name: str
    module: str
    line: int
    parameters: tuple[ParameterMetadata, ...]
    return_annotation: str | None
    docstring: str | None


def _annotation(node: ast.expr | None) -> str | None:
    if node is None:
        return None
    return ast.unparse(node)


def _parameters(arguments: ast.arguments) -> tuple[ParameterMetadata, ...]:
    parameters: list[ParameterMetadata] = []

    for argument in arguments.posonlyargs:
        parameters.append(
            ParameterMetadata(
                name=argument.arg,
                kind="positional_only",
                annotation=_annotation(argument.annotation),
            )
        )

    for argument in arguments.args:
        parameters.append(
            ParameterMetadata(
                name=argument.arg,
                kind="positional_or_keyword",
                annotation=_annotation(argument.annotation),
            )
        )

    if arguments.vararg is not None:
        parameters.append(
            ParameterMetadata(
                name=arguments.vararg.arg,
                kind="var_positional",
                annotation=_annotation(arguments.vararg.annotation),
            )
        )

    for argument in arguments.kwonlyargs:
        parameters.append(
            ParameterMetadata(
                name=argument.arg,
                kind="keyword_only",
                annotation=_annotation(argument.annotation),
            )
        )

    if arguments.kwarg is not None:
        parameters.append(
            ParameterMetadata(
                name=arguments.kwarg.arg,
                kind="var_keyword",
                annotation=_annotation(arguments.kwarg.annotation),
            )
        )

    return tuple(parameters)


def _module_name(filename: str | Path, root: Path | None = None) -> str:
    path = Path(filename)
    if root is not None:
        try:
            relative = path.resolve().relative_to(root.resolve())
        except ValueError:
            relative = path
    else:
        relative = path

    parts = list(relative.with_suffix("").parts)
    if parts and parts[-1] == "__init__":
        parts.pop()
    module = ".".join(part for part in parts if part not in {"", "."})
    return module or path.stem


def _function_metadata(
    node: ast.FunctionDef | ast.AsyncFunctionDef,
    module: str,
    qualified_name: str,
) -> FunctionMetadata:
    name = qualified_name or node.name
    return FunctionMetadata(
        name=node.name,
        qualified_name=name,
        module=module,
        line=node.lineno,
        parameters=_parameters(node.args),
        return_annotation=_annotation(node.returns),
        docstring=ast.get_docstring(node, clean=True),
    )


def parse_source(
    source: str,
    *,
    filename: str | Path = "<string>",
    root: Path | None = None,
    module: str | None = None,
) -> tuple[FunctionMetadata, ...]:
    """Parse Python source and return public function metadata.

    Parameters:
        source: Python source text to parse.
        filename: Display path used in diagnostics and module-name inference.
        root: Optional source root used to infer a relative module name.
        module: Optional explicit module name overriding inferred naming.

    Returns:
        Metadata records for public functions and methods.
    """

    display_name = str(filename)
    try:
        tree = ast.parse(source, filename=display_name)
    except SyntaxError as error:
        location = f"{display_name}:{error.lineno}" if error.lineno else display_name
        message = error.msg or "invalid Python syntax"
        raise ParserError(
            f"{location}: cannot parse Python source: {message}"
        ) from error

    resolved_module = module or _module_name(filename, root)
    functions: list[FunctionMetadata] = []

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if not node.name.startswith("_"):
                functions.append(_function_metadata(node, resolved_module, node.name))
        elif isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
            for member in node.body:
                if not isinstance(member, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                if member.name.startswith("_") and member.name != "__init__":
                    continue
                qualified_name = f"{node.name}.{member.name}"
                functions.append(
                    _function_metadata(member, resolved_module, qualified_name)
                )

    return tuple(functions)


def parse_file(
    path: str | Path, *, root: Path | None = None
) -> tuple[FunctionMetadata, ...]:
    """Read and parse one Python source file.

    Parameters:
        path: Python source file to read.
        root: Optional source root used to infer a relative module name.

    Returns:
        Metadata records for public functions and methods in the file.
    """

    source_path = Path(path)
    try:
        source = source_path.read_text(encoding="utf-8")
    except UnicodeDecodeError as error:
        raise ParserError(f"{source_path}: source is not valid UTF-8") from error
    except OSError as error:
        raise ParserError(f"{source_path}: cannot read source file: {error}") from error

    return parse_source(source, filename=source_path, root=root)


def parse_python_file(
    path: str | Path,
    *,
    root: Path | None = None,
) -> tuple[FunctionMetadata, ...]:
    """Read and parse one Python source file.

    Parameters:
        path: Python source file to read.
        root: Optional source root used to infer a relative module name.

    Returns:
        Metadata records for public functions and methods in the file.
    """

    return parse_file(path, root=root)
