# Architecture: Automated Documentation Synchronization

## 1. Architecture overview

The system is a small, local-first Python command-line tool. It reads Python
source without importing or executing it, extracts the documented public API,
and produces deterministic Markdown. The same pipeline supports:

- **Generate mode:** Developers create or update `docs/API.md` locally.
- **Check mode:** Developers or GitHub Actions compare the checked-in
  `docs/API.md` with expected generated content rendered to a managed temporary
  location. Check mode is read-only with respect to the repository.

There is no service, database, network API, or automatic commit step. Logical
responsibilities remain separated, but for capstone simplicity can be
implemented in the existing `docsync.py` CLI module. Tests reside in `tests/`
and the CI workflow in `.github/workflows/`.

The architecture follows [requirements.md](./requirements.md). Docstring
completeness uses the minimal project-defined structure in FR-5; no named
third-party convention is required.

## 2–3. Key components and responsibilities

| Component | Responsibilities |
| --- | --- |
| Source Code Scanner | Find repository Python files in stable order; exclude tests, virtual environments, caches, and build output. |
| AST Parser | Parse source with Python's `ast` module; identify public module-level functions and public methods on public classes; extract names, parameters and annotations, return annotations, docstrings, and source locations. Never execute source code. |
| Documentation Generator | Accept extracted API records and render deterministic Markdown. Local generate mode writes `docs/API.md`; check mode writes to a managed temporary location. It does not modify source code. |
| Documentation Validator | Check the project-defined docstring structure and required annotations; in check mode, compare temporary generated Markdown with the committed file. Report issues and return nonzero on failures. |
| GitHub Actions | Run Ruff, pytest, and documentation check mode on pushes and pull requests. CI may render to a managed temporary location but does not modify the repository, commit, or push generated docs. |
| pytest | Test source discovery, AST extraction, generation, completeness checks, stale-doc detection, error reporting, and command behavior. |

These are logical components, not a requirement to create a module per
component. Keep the capstone implementation simple: the scanner, parser,
generator, and validator can remain focused responsibilities in `docsync.py`,
with tests in `tests/` and workflow configuration in `.github/workflows/`.

### Project docstring contract

The validator follows the objective structure defined in FR-5:

- The first non-empty paragraph is the summary.
- When parameters exist, `Parameters:` is followed by one `name: description`
  line for each declared parameter. Entries include `self` and `cls`; varargs
  use their Python identifier without the `*` prefix.
- `Returns:` is followed by a non-empty description. A `None` return uses the
  exact description `No value is returned.`
- Headings are case-sensitive, and `Parameters:` precedes `Returns:`.

For example:

```python
def total(amount: float, count: int) -> float:
    """Calculate the total amount.

    Parameters:
        amount: Amount for one unit.
        count: Number of units.

    Returns:
        The combined amount.
    """
```

## Acceptance-criteria traceability

| Requirement acceptance criterion | Architecture component or process | Verification |
| --- | --- | --- |
| AC-1: Discover in-scope Python source | Source Code Scanner | Discovery tests cover included and excluded paths. |
| AC-2: Extract names, parameters, annotations, returns, and docstrings | AST Parser | Extraction unit tests cover supported public functions and methods and their source metadata. |
| AC-3: Generate deterministic Markdown | Documentation Generator | Renderer tests check required fields and byte-identical output for unchanged input. |
| AC-4: Detect missing or outdated docs | Documentation Validator and Documentation Generator | Check mode generates into a temporary location and compares against committed `docs/API.md`. |
| AC-5: Body-only changes do not create API-doc drift | AST Parser and Documentation Validator | Generated records include API metadata, not function bodies; integration tests verify unchanged metadata remains current. |
| AC-6: Validate docstring and annotation completeness | Documentation Validator | Unit tests cover the summary paragraph, named parameter entries, return description, and annotations using the project-defined structure in FR-5. |
| AC-7: Report validation failures clearly | Documentation Validator and error-handling process | Tests assert diagnostics, file/function context, remediation guidance, and nonzero exit status. |
| AC-8: Run automatically in GitHub Actions | GitHub Actions workflow | Workflow runs Ruff, pytest, and check mode on pushes and pull requests; failed checks fail the job. |
| AC-9: Include unit and integration tests | pytest | Unit and temporary-repository integration tests cover extraction, generation, completeness, drift, and failures. |

## 4. Technology choices and justification

- **Python 3.11 or newer:** The agreed implementation language and minimum
  runtime. Python's standard-library AST can inspect function definitions,
  annotations, and docstrings without importing application modules.
- **`ast`:** Provides syntax-aware extraction, including async functions and
  class methods, and avoids brittle source-text regular expressions.
- **Markdown:** The required human-readable output format; generated content is
  committed as `docs/API.md`.
- **pytest:** Exercises extraction, completeness checks, rendering, stale
  detection, and command behavior with isolated source fixtures.
- **GitHub Actions:** Runs quality checks on pushes and pull requests using the
  repository checkout. CI validates only; developers generate and commit
  updates.
- **Ruff:** Lints and formats Python according to repository conventions.
- **Standard library for runtime:** `argparse`, `pathlib`, `ast`, `tempfile`,
  and ordinary data structures are sufficient; no runtime framework, service,
  or database is needed.

## 5. End-to-end data flow

1. A developer changes Python source.
2. Locally, the developer runs the generator. Discovery selects in-scope files
   and sorts them deterministically.
3. The AST extractor parses each file and creates API records for public
   functions and methods.
4. The completeness validator checks each record and collects actionable
   failures. Source parse/read errors are not silently skipped.
5. If validation permits generation, the generator builds deterministic
   Markdown. Locally it writes `docs/API.md`.
6. The developer commits the source and generated Markdown together.
7. On a push or pull request, GitHub Actions runs Ruff and pytest, then invokes
   check mode.
8. Check mode repeats discovery, extraction, and validation, then writes
   generated Markdown to a managed temporary location.
9. The validator compares the temporary output with committed `docs/API.md`
   and removes the temporary artifact.
10. A match passes. Completeness issues, source errors, or missing/stale
    Markdown fail the command and therefore the workflow job.

Body-only edits that do not alter extracted API metadata do not make the
generated Markdown stale. The tool validates API metadata and docstring content;
it does not infer behavioral changes from function bodies.

## 6. Error handling

- **Unreadable or invalid source:** Identify the file and, for syntax errors,
  the line where available. Return nonzero; do not silently omit the file.
- **Incomplete API entry:** Report the module/function or method, source
  location, and missing docstring content or annotation. Report multiple
  completeness issues together where possible.
- **Missing or stale Markdown:** Identify `docs/API.md`, return nonzero, and
  tell the developer to run the local generation command and commit the result.
- **Filesystem failure:** Report the path and underlying operation failure;
  return nonzero without presenting it as a successful run.
- **Check mode:** Never modify the repository. Write generated output only to a
  managed temporary location and clean it up on success or failure. This is
  repository-read-only, not filesystem-read-only behavior.
- **Generate mode:** Write only the configured documentation file; do not
  modify source files or commit changes.

Expected input and I/O errors should be handled explicitly. Avoid broad
exception handling and success-shaped fallbacks.

## 7. Security considerations

- Parse source as syntax trees; never import, execute, or evaluate repository
  Python code to extract API details.
- Restrict source discovery to the repository root and honor the defined
  exclusions.
- Keep the local generation path fixed at `docs/API.md`; do not accept
  arbitrary output paths or commands from source content. Check-mode temporary
  output must use a system-managed temporary directory and be cleaned up.
- Treat docstrings as untrusted text when rendering Markdown. Preserve the
  project's `Parameters:` and `Returns:` structure and safely represent content
  that could break generated Markdown; do not execute or trust embedded HTML.
- Check mode is read-only. CI needs no write token, secrets, or external
  service access.
- Give the workflow least privilege (`contents: read`) and use stable,
  repository-approved action versions.

## 8. GitHub Actions integration

The workflow runs on pushes and pull requests for all branches. It should:

1. Check out the repository.
2. Set up Python 3.11 (the minimum supported version).
3. Install pytest and Ruff as validation tools.
4. Run Ruff.
5. Run `python -m pytest`.
6. Run `python docsync.py check`. The command regenerates Markdown in a
   temporary location and compares it with committed `docs/API.md`.

The workflow must fail if tests fail, completeness validation fails, or
`docs/API.md` is absent or outdated. It must not write generated documentation
into the repository, commit, or push changes. Temporary output is removed after
comparison. The intended fix is for the developer to run the generator locally
and include the updated file in the change.

## 9. Testing strategy

- **Source-discovery unit tests:** Include in-scope Python files and exclude
  tests, virtual environments, caches, and build output.
- **AST extraction unit tests:** Cover module functions, class methods,
  private/nested definitions, async definitions, parameter kinds, annotations,
  docstrings, and syntax errors.
- **Completeness unit tests:** Cover complete records and missing docstrings,
  parameter documentation, return documentation, parameter annotations, and
  return annotations. Use fixtures that exercise the project-defined summary,
  parameter-entry, and return-description structure.
- **Renderer unit tests:** Assert expected Markdown fields, stable ordering, and
  byte-identical output for unchanged records.
- **Check-mode integration tests:** Use a temporary repository to test matching
  docs, missing docs, stale docs after API metadata changes, nonzero statuses,
  actionable messages, temporary-output cleanup, and no repository writes in
  check mode.
- **Generate-mode integration tests:** Verify generation writes the expected
  `docs/API.md` and does not change source files.
- **CI validation:** The GitHub Actions job runs lint, tests, and the same
  read-only documentation check used locally.

## 10. Mermaid diagrams

### Component diagram

```mermaid
flowchart LR
    Dev[Developer]
    Src[(Python source files)]
    Scanner[Source Code Scanner]
    Parser[AST Parser]
    Generator[Documentation Generator]
    Validator[Documentation Validator]
    Docs[(docs/API.md)]
    Temp[(Temporary generated Markdown)]
    Actions[GitHub Actions]
    Pytest[pytest]

    Dev -->|generate locally| Generator
    Src --> Scanner
    Scanner -->|in-scope files| Parser
    Parser -->|API records| Generator
    Parser -->|API records| Validator
    Generator -->|generate mode writes| Docs
    Generator -->|check mode writes| Temp
    Temp -->|generated content| Validator
    Docs -->|committed content| Validator
    Validator -->|result and diagnostics| Dev
    Actions -->|run automated tests| Pytest
    Actions -->|run check mode| Validator
```

### Sequence diagram

```mermaid
sequenceDiagram
    actor Developer
    participant Scanner as Source Code Scanner
    participant Parser as AST extractor
    participant Generator as Documentation Generator
    participant Validator as Documentation Validator
    participant Files as Repository files
    participant Temp as Temporary location
    participant Actions as GitHub Actions
    participant Tests as pytest

    Developer->>Generator: python docsync.py generate
    Generator->>Scanner: Discover in-scope Python files
    Scanner->>Parser: Parse files in stable order
    Parser-->>Generator: API records and source locations
    Generator->>Validator: Validate API records
    Validator-->>Generator: Completeness result
    alt Validation succeeds
        Generator->>Files: Render and write docs/API.md
        Generator-->>Developer: Success
    else Validation fails
        Generator-->>Developer: Diagnostics and nonzero status
    end
    Developer->>Actions: Push or open pull request with committed docs
    Actions->>Actions: Run Ruff
    Actions->>Tests: Run pytest suite
    Actions->>Validator: python docsync.py check
    Validator->>Scanner: Discover in-scope Python files
    Scanner->>Parser: Parse files
    Parser-->>Validator: API records
    Validator->>Generator: Render expected Markdown
    Generator->>Temp: Write generated Markdown
    Generator-->>Validator: Temporary output path
    Validator->>Files: Read committed docs/API.md
    Validator->>Temp: Read generated Markdown
    Validator->>Validator: Compare generated and committed content
    Validator->>Temp: Remove temporary artifact
    alt Content matches and is complete
        Validator-->>Actions: Exit 0
        Actions-->>Developer: Workflow passes
    else Incomplete, missing, or stale
        Validator-->>Actions: Diagnostics and nonzero exit
        Actions-->>Developer: Workflow fails with remediation
    end
```
