"""Deterministic Markdown API documentation generation."""

from __future__ import annotations

import html
import os
import tempfile
from collections.abc import Iterable
from pathlib import Path

from docsync.parser import FunctionMetadata


def _signature(function: FunctionMetadata) -> str:
    parameters = []
    for parameter in function.parameters:
        rendered = parameter.name
        if parameter.annotation is not None:
            rendered += f": {parameter.annotation}"
        parameters.append(rendered)

    signature = f"{function.qualified_name}({', '.join(parameters)})"
    if function.return_annotation is not None:
        signature += f" -> {function.return_annotation}"
    return signature


def _description(function: FunctionMetadata) -> str:
    if not function.docstring or not function.docstring.strip():
        return "No description provided."

    return "\n".join(
        f"> {html.escape(line, quote=False)}" if line else ">"
        for line in function.docstring.strip().splitlines()
    )


def generate_markdown(functions: Iterable[FunctionMetadata]) -> str:
    """Generate deterministic Markdown for public API metadata.

    Parameters:
        functions: Public API metadata to render.

    Returns:
        The generated Markdown document.
    """

    ordered = sorted(
        functions,
        key=lambda function: (
            function.module,
            function.qualified_name,
            function.line,
        ),
    )

    lines = ["# API Documentation", ""]
    if not ordered:
        lines.extend(["No public API documentation available.", ""])
        return "\n".join(lines)

    current_module: str | None = None
    for function in ordered:
        if function.module != current_module:
            current_module = function.module
            lines.extend([f"## Module: `{current_module}`", ""])

        lines.extend(
            [
                f"## {function.qualified_name}",
                "",
                "**Signature:**",
                "",
                "```python",
                f"{_signature(function)}",
                "```",
                "",
                "**Parameters:**",
                "",
            ]
        )

        if function.parameters:
            for parameter in function.parameters:
                annotation = parameter.annotation or "Not annotated"
                lines.append(
                    f"- `{parameter.name}` (`{parameter.kind}`): `{annotation}`"
                )
        else:
            lines.append("- None")

        lines.extend(
            [
                "",
                "**Return Type:**",
                "",
                f"`{function.return_annotation or 'Not annotated'}`",
                "",
                "**Description:**",
                "",
                _description(function),
                "",
            ]
        )

    return "\n".join(lines).rstrip() + "\n"


def generate_documentation(functions: Iterable[FunctionMetadata]) -> str:
    """Generate Markdown documentation from public API metadata.

    Parameters:
        functions: Public API metadata to render.

    Returns:
        The generated Markdown document.
    """

    return generate_markdown(functions)


def write_documentation(
    functions: Iterable[FunctionMetadata],
    output_path: str | Path,
) -> Path:
    """Generate Markdown and write it to a UTF-8 file.

    Parameters:
        functions: Public API metadata to render.
        output_path: Destination path for the generated Markdown.

    Returns:
        The path written.
    """

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as temporary:
            temporary.write(generate_markdown(functions))
            temporary_path = Path(temporary.name)
        os.replace(temporary_path, path)
    except OSError:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
        raise
    return path
