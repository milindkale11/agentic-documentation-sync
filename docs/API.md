# API Documentation

## Module: `examples.sample_api`

## add

**Signature:**

```python
add(a: int, b: int) -> int
```

**Parameters:**

- `a` (`positional_or_keyword`): `int`
- `b` (`positional_or_keyword`): `int`

**Return Type:**

`int`

**Description:**

> Add two integers.
>
> Parameters:
>     a: First integer.
>     b: Second integer.
>
> Returns:
>     Their sum.

## multiply

**Signature:**

```python
multiply(a: int, b: int) -> int
```

**Parameters:**

- `a` (`positional_or_keyword`): `int`
- `b` (`positional_or_keyword`): `int`

**Return Type:**

`int`

**Description:**

> Multiply two integers.
>
> Parameters:
>     a: First integer.
>     b: Second integer.
>
> Returns:
>     Their product.

## subtract

**Signature:**

```python
subtract(a: int, b: int) -> int
```

**Parameters:**

- `a` (`positional_or_keyword`): `int`
- `b` (`positional_or_keyword`): `int`

**Return Type:**

`int`

**Description:**

> Return the difference between two integers.
>
> Parameters:
>     a: First integer.
>     b: Second integer.
>
> Returns:
>     The difference between the integers.

## Module: `src.docsync.cli`

## main

**Signature:**

```python
main(argv: Sequence[str] | None) -> int
```

**Parameters:**

- `argv` (`positional_or_keyword`): `Sequence[str] | None`

**Return Type:**

`int`

**Description:**

> Run the CLI and return a process-compatible status code.
>
> Parameters:
>     argv: Optional command-line arguments to parse.
>
> Returns:
>     The process-compatible exit status.

## Module: `src.docsync.generator`

## generate_documentation

**Signature:**

```python
generate_documentation(functions: Iterable[FunctionMetadata]) -> str
```

**Parameters:**

- `functions` (`positional_or_keyword`): `Iterable[FunctionMetadata]`

**Return Type:**

`str`

**Description:**

> Generate Markdown documentation from public API metadata.
>
> Parameters:
>     functions: Public API metadata to render.
>
> Returns:
>     The generated Markdown document.

## generate_markdown

**Signature:**

```python
generate_markdown(functions: Iterable[FunctionMetadata]) -> str
```

**Parameters:**

- `functions` (`positional_or_keyword`): `Iterable[FunctionMetadata]`

**Return Type:**

`str`

**Description:**

> Generate deterministic Markdown for public API metadata.
>
> Parameters:
>     functions: Public API metadata to render.
>
> Returns:
>     The generated Markdown document.

## write_documentation

**Signature:**

```python
write_documentation(functions: Iterable[FunctionMetadata], output_path: str | Path) -> Path
```

**Parameters:**

- `functions` (`positional_or_keyword`): `Iterable[FunctionMetadata]`
- `output_path` (`positional_or_keyword`): `str | Path`

**Return Type:**

`Path`

**Description:**

> Generate Markdown and write it to a UTF-8 file.
>
> Parameters:
>     functions: Public API metadata to render.
>     output_path: Destination path for the generated Markdown.
>
> Returns:
>     The path written.

## Module: `src.docsync.parser`

## parse_file

**Signature:**

```python
parse_file(path: str | Path, root: Path | None) -> tuple[FunctionMetadata, ...]
```

**Parameters:**

- `path` (`positional_or_keyword`): `str | Path`
- `root` (`keyword_only`): `Path | None`

**Return Type:**

`tuple[FunctionMetadata, ...]`

**Description:**

> Read and parse one Python source file.
>
> Parameters:
>     path: Python source file to read.
>     root: Optional source root used to infer a relative module name.
>
> Returns:
>     Metadata records for public functions and methods in the file.

## parse_python_file

**Signature:**

```python
parse_python_file(path: str | Path, root: Path | None) -> tuple[FunctionMetadata, ...]
```

**Parameters:**

- `path` (`positional_or_keyword`): `str | Path`
- `root` (`keyword_only`): `Path | None`

**Return Type:**

`tuple[FunctionMetadata, ...]`

**Description:**

> Read and parse one Python source file.
>
> Parameters:
>     path: Python source file to read.
>     root: Optional source root used to infer a relative module name.
>
> Returns:
>     Metadata records for public functions and methods in the file.

## parse_source

**Signature:**

```python
parse_source(source: str, filename: str | Path, root: Path | None, module: str | None) -> tuple[FunctionMetadata, ...]
```

**Parameters:**

- `source` (`positional_or_keyword`): `str`
- `filename` (`keyword_only`): `str | Path`
- `root` (`keyword_only`): `Path | None`
- `module` (`keyword_only`): `str | None`

**Return Type:**

`tuple[FunctionMetadata, ...]`

**Description:**

> Parse Python source and return public function metadata.
>
> Parameters:
>     source: Python source text to parse.
>     filename: Display path used in diagnostics and module-name inference.
>     root: Optional source root used to infer a relative module name.
>     module: Optional explicit module name overriding inferred naming.
>
> Returns:
>     Metadata records for public functions and methods.

## Module: `src.docsync.validator`

## ValidationResult.exit_code

**Signature:**

```python
ValidationResult.exit_code(self) -> int
```

**Parameters:**

- `self` (`positional_or_keyword`): `Not annotated`

**Return Type:**

`int`

**Description:**

> Return a process-compatible status code.
>
> Parameters:
>     self: This validation result.
>
> Returns:
>     Zero for success or one when validation failed.

## ValidationResult.is_valid

**Signature:**

```python
ValidationResult.is_valid(self) -> bool
```

**Parameters:**

- `self` (`positional_or_keyword`): `Not annotated`

**Return Type:**

`bool`

**Description:**

> Report whether validation succeeded.
>
> Parameters:
>     self: This validation result.
>
> Returns:
>     Whether the result contains no errors.

## validate_documentation

**Signature:**

```python
validate_documentation(source_files: Sequence[str | Path], documentation_path: str | Path, root: str | Path | None) -> ValidationResult
```

**Parameters:**

- `source_files` (`positional_or_keyword`): `Sequence[str | Path]`
- `documentation_path` (`positional_or_keyword`): `str | Path`
- `root` (`keyword_only`): `str | Path | None`

**Return Type:**

`ValidationResult`

**Description:**

> Parse sources, validate docstrings, and compare generated Markdown.
>
> Parameters:
>     source_files: Python source files to process.
>     documentation_path: Path to the committed Markdown document.
>     root: Optional source root for relative module names.
>
> Returns:
>     Validation errors, if any.

## validate_functions

**Signature:**

```python
validate_functions(functions: Iterable[FunctionMetadata]) -> ValidationResult
```

**Parameters:**

- `functions` (`positional_or_keyword`): `Iterable[FunctionMetadata]`

**Return Type:**

`ValidationResult`

**Description:**

> Validate the agreed docstring contract for public function metadata.
>
> Parameters:
>     functions: Public function metadata to validate.
>
> Returns:
>     Validation errors, if any.

## validate_generated_documentation

**Signature:**

```python
validate_generated_documentation(expected_markdown: str, documentation_path: str | Path) -> ValidationResult
```

**Parameters:**

- `expected_markdown` (`positional_or_keyword`): `str`
- `documentation_path` (`positional_or_keyword`): `str | Path`

**Return Type:**

`ValidationResult`

**Description:**

> Compare generated Markdown with the committed documentation file.
>
> Parameters:
>     expected_markdown: Freshly generated Markdown content.
>     documentation_path: Path to the committed Markdown document.
>
> Returns:
>     Validation errors, if any.

## validate_project

**Signature:**

```python
validate_project(source_files: Sequence[str | Path], documentation_path: str | Path, root: str | Path | None) -> ValidationResult
```

**Parameters:**

- `source_files` (`positional_or_keyword`): `Sequence[str | Path]`
- `documentation_path` (`positional_or_keyword`): `str | Path`
- `root` (`keyword_only`): `str | Path | None`

**Return Type:**

`ValidationResult`

**Description:**

> Parse sources, validate docstrings, and compare generated Markdown.
>
> Parameters:
>     source_files: Python source files to process.
>     documentation_path: Path to the committed Markdown document.
>     root: Optional source root for relative module names.
>
> Returns:
>     Validation errors, if any.
