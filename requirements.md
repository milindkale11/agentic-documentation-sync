# Requirements: Automated Documentation Sync

## Project objective

Keep Markdown API documentation accurate and up to date with Python source
code by extracting public API details, generating documentation locally, and
validating committed documentation in continuous integration.

## User story

As a software developer, I want API documentation to stay synchronized with
Python source code, so that developers can access accurate and current
documentation.

## Scope and decisions

- Python is the only supported source language for the first version.
- Generated API documentation uses Markdown.
- The committed output destination is `docs/API.md`.
- Source scanning starts at the repository root and excludes tests, virtual
  environments, cache/build output, and the configured standard exclusions.
- Symlinked files and directories are skipped.
- Public module-level functions and public methods on public classes are the
  public API. Private and nested definitions are excluded.
- Developers can generate documentation locally.
- CI validates whether committed documentation matches freshly generated
  documentation; CI does not automatically commit or modify generated files.
- The CI pipeline fails with a clear error message when documentation is
  outdated or validation fails.
- Public functions must have complete docstrings. Private functions may be
  excluded from generated documentation and completeness validation.

## Functional requirements

### FR-1: Detect Python source files

The system shall identify the in-scope Python source files to process, while
excluding configured or standard non-source directories such as virtual
environments.

### FR-2: Extract API information

For each in-scope public function, the system shall extract its name,
parameters, return type annotation when present, and docstring.

### FR-3: Validate public function docstrings

The system shall report public functions that do not have a complete
docstring. A complete docstring shall follow the project contract:

- The first non-empty paragraph is a non-empty summary.
- If the function has parameters, a case-sensitive `Parameters:` heading is
  followed by one `name: description` entry for each declared parameter, in
  signature order. Each description is non-empty. Entries include `self` and
  `cls`; for `*args` and `**kwargs`, use the parameter name without the
  prefix.
- A case-sensitive `Returns:` heading is followed by a non-empty description.
  For a function annotated as returning `None`, the description is exactly
  `No value is returned.`
- When both headings are present, `Parameters:` precedes `Returns:`.

Private functions may be excluded from this validation. The contract does not
require inferring absent return annotations.

### FR-4: Generate Markdown documentation

The system shall generate Markdown API documentation from extracted Python
source information using stable ordering and formatting.

### FR-5: Detect outdated documentation

The system shall compare freshly generated documentation with the committed
documentation and identify differences.

### FR-6: Validate documentation completeness

The system shall validate that required public API information is present in
the generated documentation and report missing information.

### FR-7: Support local generation

Developers shall be able to run the documentation generator locally to create
or update the Markdown API documentation.

### FR-8: Validate in continuous integration

GitHub Actions shall run tests and documentation validation automatically.
Validation shall compare generated output against committed documentation
without changing or committing repository files.

### FR-9: Report failures clearly

When parsing, completeness, or freshness validation fails, the system shall
return a failing result and explain the affected file or API element and the
reason for failure.

## Non-functional requirements

### NFR-1: Deterministic output

Given unchanged source files and configuration, repeated documentation
generation shall produce identical Markdown output.

### NFR-2: Bounded source scanning

Source scanning shall avoid virtual environments and other configured
non-source directories.

### NFR-3: Maintainability

The implementation shall use Python and the standard library where practical,
and keep source scanning, extraction, generation, and validation separately
testable.

### NFR-4: Cross-platform behavior

The tool shall use cross-platform path and file handling so it can be run
locally and in GitHub Actions on supported runners.

### NFR-5: Safe CI behavior

The CI workflow shall validate documentation without requiring write
permissions to update or commit generated documentation.

## Measurable acceptance criteria

### AC-1: Detect Python source

Given an in-scope `.py` file, the scanner includes it in documentation
processing. Python files in excluded directories, including virtual
environments, are not processed.

### AC-2: Extract function details

Given a public Python function with a name, parameters, return annotation,
and docstring, extraction returns those details accurately. If a return
annotation is absent, the tool reports it as absent rather than inferring a
type.

### AC-3: Exclude private functions

Given a private function, the generator and public-docstring completeness
validator exclude it from the public API documentation requirements.

### AC-4: Validate public docstrings

Given a public function with a missing or incomplete docstring, validation
fails and identifies the function and the missing contract element. In
particular, validation fails for an empty summary, a missing parameter entry,
an empty parameter description, parameter entries out of signature order, a
missing or empty `Returns:` section, or headings in the wrong order. Given
public functions with docstrings that satisfy the contract in FR-3, validation
passes. Private functions are excluded.

### AC-5: Generate Markdown API documentation

Given valid in-scope Python source, the generator produces Markdown containing
the public function names, parameters, available return annotations, and
docstrings.

### AC-6: Produce deterministic output

Generating documentation twice from unchanged source and configuration
produces byte-for-byte identical Markdown.

### AC-7: Detect stale documentation

Given committed documentation that differs from freshly generated output,
validation fails and identifies that the documentation is outdated. Given
matching output, validation passes.

### AC-8: Run locally without modifying unrelated files

Running the local generation command creates or updates the generated
Markdown documentation and does not modify source files.

### AC-9: Validate in GitHub Actions without committing

The GitHub Actions workflow runs tests and documentation validation. It does
not modify or commit generated documentation. The workflow fails when tests
fail or documentation validation fails.

### AC-10: Report syntax and validation errors

Given a Python syntax or parsing error, or a documentation completeness or
freshness failure, the command exits unsuccessfully and reports the relevant
file or API element and an actionable reason.

### AC-11: Test coverage

Automated unit tests cover source extraction, Markdown generation, and
documentation validation. An integration test covers the end-to-end
generation and freshness-check flow.

## Assumptions and dependencies

- The project repository and its Python source code are available to the tool
  at runtime.
- The generated Markdown documentation is committed to the repository.
- The tool can distinguish public functions from private functions using
  Python naming conventions.
- Return types are taken from source annotations; the tool does not infer
  missing types.
- GitHub Actions is available to run the automated validation workflow.
- pytest is used for automated unit and integration tests.

## Scope and exclusions

- Python source code only for the first version.
- Markdown API documentation only.
- Local generation and CI validation are in scope; automatic CI commits are
  excluded.
- Private functions are not required to have public API documentation.
- Runtime type inference, non-Python languages, other output formats, and
  automatic documentation commits are out of scope.

## Open questions
None. The implementation decisions for output, source scope, and public API
boundary are recorded above.
