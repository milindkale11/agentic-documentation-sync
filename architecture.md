# Architecture: Automated Documentation Sync

## 1. Architecture overview

The system is a local-first Python command-line tool that reads Python source,
extracts public API metadata, generates Markdown, and checks whether committed
documentation is current. It does not need a web service, database, or network
access.

The tool has two modes:

- **Generate:** Developers generate or update the committed Markdown
  documentation locally.
- **Check:** Developers and GitHub Actions generate expected Markdown in a
  temporary location and compare it with the committed documentation. Check
  mode does not modify repository files.

Implementation responsibilities are separated for testability but do not
require a separate module or package for every component. A small CLI can
orchestrate source discovery, AST extraction, validation, rendering, and
comparison.

The generated-file path is `docs/API.md`. Source scanning starts at the
repository root, excludes tests, virtual environments, cache/build output, and
configured standard exclusions, and skips symlinked files and directories.
Public module-level functions and public methods on public classes are in
scope; private and nested definitions are excluded.

## 2–3. Key components and responsibilities

| Component | Responsibilities |
| --- | --- |
| CLI and Orchestrator | Expose local generation and check operations; coordinate the processing pipeline; return a failing exit status when validation fails. |
| Source Scanner | Find in-scope Python files under the repository root in stable order; skip configured or standard non-source directories, including virtual environments. |
| AST Extractor | Parse Python with the standard-library `ast` module; extract public function names, parameters, available return annotations, docstrings, and source locations without importing or executing code. |
| Completeness Validator | Check public functions for the agreed complete-docstring requirements and report missing required API information. Exclude private functions. |
| Markdown Renderer | Convert extracted API records into consistently ordered, deterministic Markdown. |
| Freshness Checker | In check mode, compare freshly rendered Markdown with the committed documentation and report missing or outdated output. |
| GitHub Actions | Run automated tests and documentation check mode; fail the workflow on test or documentation validation failures. |
| pytest suite | Test discovery, extraction, completeness validation, rendering, freshness checks, error reporting, and end-to-end behavior. |

These are logical boundaries. Keep the capstone implementation simple and
avoid introducing a service, database, runtime framework, or unnecessary
dependencies.

### Project docstring contract

The Completeness Validator applies the contract defined in FR-3:

- The first non-empty paragraph is the summary and must contain text.
- If parameters exist, the case-sensitive `Parameters:` heading is followed
  by one non-empty `name: description` entry per declared parameter in
  signature order. Include `self` and `cls`. For `*args` and `**kwargs`, use
  the parameter name without the prefix.
- The case-sensitive `Returns:` heading is followed by a non-empty
  description. For a function annotated as returning `None`, the description
  is exactly `No value is returned.`
- When both headings are present, `Parameters:` precedes `Returns:`.

The validator reports which contract element is missing. Return annotations
are extracted when present; missing annotations are not inferred.

## 4. Technology choices and justification

- **Python:** The only source language in the first version and the language
  used to implement the tool.
- **`ast`:** Parses Python syntax and exposes function definitions, parameters,
  annotations, and docstrings without executing source code.
- **`pathlib`:** Provides cross-platform path handling for local use and CI.
- **Markdown:** The required human-readable API documentation format.
- **`tempfile`:** Supports isolated check-mode output without writing generated
  content into the repository.
- **pytest:** Provides fast unit tests and integration tests using temporary
  source trees and documentation files.
- **GitHub Actions:** Automatically runs tests and documentation validation on
  repository changes.
- **Ruff:** Fits the repository's Python linting and formatting conventions;
  include it in CI alongside tests and documentation validation.

Use the Python standard library for runtime behavior where practical. The
architecture does not require a runtime dependency for parsing or generating
Markdown.

## 5. End-to-end data flow

### Local generation

1. A developer changes Python source.
2. The developer runs the generation command.
3. The scanner discovers in-scope Python files in deterministic order.
4. The AST extractor parses each file and builds API records for public
   functions. It records return annotations when present and does not infer
   missing types.
5. The completeness validator checks each public function's docstring against
   the FR-3 project contract and reports missing elements.
6. If parsing and validation succeed, the renderer produces deterministic
   Markdown and writes it to the configured documentation destination.
7. The developer reviews and commits the source and generated documentation.

### CI check

1. A push or pull request starts the GitHub Actions workflow.
2. The workflow runs Ruff and pytest.
3. The documentation check repeats discovery, extraction, completeness
   validation, and rendering.
4. The check writes generated output to a managed temporary location and
   compares it with the committed Markdown.
5. A match passes. Missing, incomplete, or outdated documentation produces a
   clear diagnostic and a nonzero exit status.
6. Temporary output is removed. CI does not modify or commit generated files.

## 6. Error handling

- **Source read or parse errors:** Report the affected path and line number
  when available. Stop validation with a nonzero exit status rather than
  silently skipping the file.
- **Incomplete docstrings or API information:** Identify the public function
  and the missing FR-3 contract element.
- **Missing or stale documentation:** Identify the documentation destination,
  explain that it is absent or outdated, and provide the local regeneration
  command.
- **Filesystem errors:** Report the affected path and operation, and exit
  unsuccessfully.
- **Temporary output errors:** Report failure to create, read, compare, or
  clean up temporary output. Do not treat a failed comparison as success.

Handle expected I/O and parsing errors explicitly. Avoid broad exception
handling and success-shaped fallbacks. Where possible, collect multiple
independent completeness findings in one run to make correction efficient.

## 7. Security considerations

- Parse source with `ast`; do not import, execute, or evaluate repository code.
- Restrict discovery to the repository root and configured source scope.
- Skip symlinks rather than following files or directories outside the source
  boundary.
- Exclude virtual environments and other configured non-source directories to
  avoid scanning unrelated or generated files.
- Treat docstrings as untrusted text. Render them as Markdown content without
  executing embedded HTML or commands.
- In check mode, write only to a system-managed temporary location and do not
  modify the checkout.
- The workflow requires no repository write token, secrets, or external
  service access for documentation validation.
- Give the workflow least privilege, using read-only repository access unless
  another CI step demonstrably requires more.

## 8. GitHub Actions integration

Configure GitHub Actions to run the workflow for repository changes, including
pull requests and pushes according to the repository's branch policy. The job
pins reviewed action commit SHAs and installs the constrained versions from
`requirements-dev.txt`. The job should:

1. Check out the repository.
2. Set up the Python version supported by the project.
3. Install the project's test and lint tools.
4. Run Ruff.
5. Run `python -m pytest`.
6. Run the documentation check command.

Any failing test, lint check, parse/completeness validation, or documentation
comparison fails the job. The check command must not update, commit, or push
generated Markdown. Developers resolve drift by generating documentation
locally and committing the update.

## 9. Testing strategy

- **Source scanner unit tests:** Verify in-scope Python files are included,
  excluded directories are skipped, and file ordering is stable.
- **AST extraction unit tests:** Verify function names, parameters, available
  return annotations, docstrings, and source locations are extracted
  accurately; verify missing annotations are represented as absent.
- **Completeness unit tests:** Verify missing or incomplete public docstrings
  fail with actionable details and private functions are excluded. Cover an
  empty summary, missing parameter entries, empty parameter descriptions,
  missing or empty return descriptions, parameter ordering, `self`/`cls`,
  varargs, and the exact `None` return description.
- **Renderer unit tests:** Verify required extracted details appear in
  Markdown and unchanged input produces byte-identical output.
- **Freshness-check unit tests:** Verify matching documentation passes while
  missing or differing documentation fails with a clear message.
- **Integration tests:** Use temporary source and documentation trees to
  exercise generation and check end to end, including failure exit status and
  ensuring check mode leaves repository files unchanged.
- **CI validation:** Run the same pytest suite and documentation check command
  locally and in GitHub Actions.

## 10. Acceptance-criteria traceability

| Requirement | Component or process | Verification |
| --- | --- | --- |
| AC-1: Detect in-scope Python source and exclude virtual environments | Source Scanner | Scanner tests include source files and exclude configured non-source directories. |
| AC-2: Extract function details and preserve absent return annotations | AST Extractor | Unit tests assert names, parameters, annotations, and docstrings, including an unannotated return. |
| AC-3: Exclude private functions from public documentation requirements | Source Scanner and Completeness Validator | Tests verify private functions do not fail public completeness validation. |
| AC-4: Validate complete public docstrings | Completeness Validator | Tests cover each FR-3 contract element, including required parameter entries, heading order, return descriptions, and private-function exclusion. |
| AC-5: Generate Markdown with extracted API details | Markdown Renderer | Renderer tests verify names, parameters, available return annotations, and docstrings. |
| AC-6: Produce deterministic output | Scanner and Markdown Renderer | Repeated generation over unchanged inputs is byte-for-byte identical. |
| AC-7: Detect outdated documentation | Freshness Checker | Matching output passes; stale output fails and identifies drift. |
| AC-8: Generate locally without modifying source files | CLI and Markdown Renderer | Integration test verifies only the configured documentation destination changes. |
| AC-9: Run tests and validate documentation in GitHub Actions without committing | GitHub Actions and check mode | Workflow runs pytest and check mode; check-mode integration verifies no repository writes. |
| AC-10: Report syntax and validation failures clearly | AST Extractor, Validator, and CLI | Tests assert file/API context, actionable diagnostics, and nonzero status. |
| AC-11: Include unit and integration tests | pytest suite | CI runs unit and end-to-end tests for extraction, generation, and validation. |

## 11. Mermaid diagrams

### Component diagram

```mermaid
flowchart LR
    Dev[Developer]
    Source[(Python source)]
    Scanner[Source Scanner]
    Extractor[AST Extractor]
    Completeness[Completeness Validator]
    Renderer[Markdown Renderer]
    Checker[Freshness Checker]
    Committed[(Committed Markdown)]
    Temp[(Temporary Markdown)]
    CLI[CLI and Orchestrator]
    Actions[GitHub Actions]
    Tests[pytest]

    Dev -->|generate or check| CLI
    CLI --> Scanner
    Source --> Scanner
    Scanner -->|in-scope files| Extractor
    Extractor -->|API records| Completeness
    Completeness -->|valid records| Renderer
    Renderer -->|generate mode| Committed
    Renderer -->|check mode| Temp
    Temp --> Checker
    Committed --> Checker
    Checker -->|diagnostics and status| CLI
    Actions --> Tests
    Actions -->|run check mode| CLI
```

### Sequence diagram

```mermaid
sequenceDiagram
    actor Developer
    participant CLI as CLI and Orchestrator
    participant Scanner as Source Scanner
    participant AST as AST Extractor
    participant Validator as Completeness Validator
    participant Renderer as Markdown Renderer
    participant Files as Repository files
    participant Temp as Temporary location
    participant Actions as GitHub Actions
    participant Tests as pytest

    Developer->>CLI: Run local generate command
    CLI->>Scanner: Discover in-scope Python files
    Scanner->>AST: Pass files in stable order
    AST-->>CLI: Return extracted API records
    CLI->>Validator: Validate public function docstrings
    Validator-->>CLI: Return validation result
    alt Parsing and completeness succeed
        CLI->>Renderer: Render API records
        Renderer->>Files: Write configured Markdown destination
        CLI-->>Developer: Report success
    else Validation fails
        CLI-->>Developer: Report diagnostics and nonzero status
    end

    Developer->>Actions: Push or open pull request
    Actions->>Actions: Run Ruff
    Actions->>Tests: Run pytest
    Actions->>CLI: Run documentation check
    CLI->>Scanner: Discover and parse source
    Scanner->>AST: Pass files in stable order
    AST-->>CLI: Return extracted API records
    CLI->>Validator: Validate completeness
    Validator-->>CLI: Return validation result
    CLI->>Renderer: Render expected Markdown
    Renderer->>Temp: Write temporary output
    CLI->>Files: Read committed Markdown
    CLI->>Temp: Compare generated and committed content
    CLI->>Temp: Clean up temporary output
    alt Documentation matches and validation passes
        CLI-->>Actions: Exit successfully
        Actions-->>Developer: Workflow passes
    else Documentation is missing, stale, or incomplete
        CLI-->>Actions: Diagnostics and nonzero exit
        Actions-->>Developer: Workflow fails
    end
```
