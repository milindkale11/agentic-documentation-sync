# Independent Design Review

## Review scope

This review evaluates [requirements.md](./requirements.md) and
[architecture.md](./architecture.md) only. It does not assess source-code
correctness or implementation conformance.

## Executive summary

The proposed architecture is appropriately small for a capstone: it uses a
scanner, AST parser, generator, validator, GitHub Actions, and pytest without
adding a service or database. The data flow and acceptance-criteria traceability
are generally clear.

There are no Critical findings. The two High findings are resolved in the
approved design updates: a testable project-defined docstring structure is
specified, and CI's temporary rendering is distinguished from changes to the
repository. The remaining findings are improvements to scope definition,
output safety, and operational reliability.

### Priority definitions

- **P1:** Resolve before implementation because behavior or acceptance is
  ambiguous.
- **P2:** Resolve before the first release or before enabling the affected
  workflow behavior.
- **P3:** Improvement or risk to revisit as repository needs grow.

## Findings

### DR-01 — Docstring completeness is not objectively defined

- **Classification:** High
- **Priority:** P1
- **Status:** Resolved by the approved requirements and architecture updates.
- **Description:** At review time, the requirements specified docstring
  coverage but left the machine-checkable recognition rule open.
- **Impact:** Without a defined rule, completeness checks and AC-6 tests could
  not produce consistent results.
- **Resolution:** The approved design now requires a first non-empty summary
  paragraph, exactly one single-line `name: description` entry for each
  declared parameter when parameters exist, and a non-empty `Returns:`
  description. Headings are case-sensitive; parameter entries include
  `self`/`cls`, and `None` returns use `No value is returned.` No named
  third-party convention is required.

### DR-02 — CI generation behavior is ambiguous across the documents

- **Classification:** High
- **Priority:** P1
- **Status:** Resolved by the approved requirements and architecture updates.
- **Description:** At review time, FR-6 could be read as prohibiting the
  temporary Markdown rendering required by check mode.
- **Impact:** This could lead to different interpretations of CI behavior.
- **Resolution:** CI may render expected Markdown in a managed temporary
  location for comparison, but must not modify the working tree, commit, or
  push generated documentation. The documents now distinguish repository
  read-only behavior from temporary filesystem writes.

### DR-03 — Public-constructor coverage is unclear

- **Classification:** Medium
- **Priority:** P2
- **Description:** The scope excludes definitions whose names start with an
  underscore, while the architecture includes public methods on public
  classes. Python constructors such as `__init__` start with underscores but
  define a public way to create an object.
- **Impact:** A class's initialization parameters and documentation may be
  omitted even when they are part of the API developers need to use.
- **Recommended correction:** Decide whether public constructors are in scope.
  If they are, explicitly include constructor signatures/docstrings as a
  special case while continuing to exclude private methods. Add extraction
  tests for the chosen behavior.

### DR-04 — Local generation failure atomicity is unspecified

- **Classification:** Medium
- **Priority:** P2
- **Description:** The architecture says generation occurs when validation
  permits it, but neither document states whether an existing `docs/API.md`
  must remain unchanged after a validation or write failure.
- **Impact:** A failed or interrupted local generation could leave partial
  output or replace a previously valid document, making recovery unclear.
- **Recommended correction:** Specify that generation validates before
  replacing the checked-in output, writes to a temporary file in the
  destination directory, and atomically replaces `docs/API.md` only after a
  successful complete write. Preserve the prior file on failure and test this
  behavior.

### DR-05 — Markdown handling of untrusted docstrings needs a concrete rule

- **Classification:** Medium
- **Priority:** P2
- **Description:** The architecture correctly treats docstrings as untrusted,
  but “escape or safely represent” does not define how headings, code fences,
  tables, raw HTML, or links are rendered.
- **Impact:** A docstring can break the generated Markdown structure or render
  unintended markup in repository viewers. Output may also become malformed
  for ordinary docstrings containing Markdown delimiters.
- **Recommended correction:** Define a deterministic rendering/escaping policy
  for docstrings and test adversarial and delimiter-heavy examples. Keep the
  renderer from interpreting embedded content as executable or trusted markup.

### DR-06 — Source-root and symlink boundaries are underspecified

- **Classification:** Medium
- **Priority:** P2
- **Description:** Source discovery is described as repository-rooted with
  directory exclusions, but the documents do not define exact exclusion
  patterns or how symlinked Python files are handled.
- **Impact:** Discovery can include unintended generated/dependency files or,
  depending on traversal and path handling, read a symlink target outside the
  checkout. This affects repeatability and CI trust boundaries.
- **Recommended correction:** Specify the excluded directory names/patterns
  and whether symlinks are skipped. If symlinks are supported, resolve each
  source path and verify it remains within the repository root. Add tests for
  excluded paths and symlink behavior where the platform supports it.

### DR-07 — CI dependency and action versions are not reproducible

- **Classification:** Medium
- **Priority:** P2
- **Description:** The architecture calls for stable, repository-approved
  action versions, but does not state an immutable pinning policy or how pytest
  and Ruff versions are controlled.
- **Impact:** Floating action tags or package versions can change CI behavior
  without a repository change and expand supply-chain exposure.
- **Recommended correction:** Pin GitHub Actions to reviewed commit SHAs (or
  document an approved update policy) and constrain pytest/Ruff versions in a
  small development requirements/constraints file. Update pins deliberately
  and keep CI permissions read-only.

### DR-08 — Performance and growth expectations are intentionally unbounded

- **Classification:** Low
- **Priority:** P3
- **Description:** Each validation scans all in-scope Python files and renders
  the complete API document. The requirements explicitly set no performance or
  repository-size target.
- **Impact:** This is simple and reliable for a capstone, but runtime will grow
  with repository size and the workflow runs on every push and pull request.
- **Recommended correction:** Keep the full scan for the initial version.
  Measure a representative repository before adding complexity; define a
  runtime budget or incremental scanning only if observed CI time becomes a
  problem.

### DR-09 — Supported developer platforms are not enumerated

- **Classification:** Low
- **Priority:** P3
- **Description:** NFR-3 requires support on “supported developer platforms,”
  but does not name them. The workflow description identifies Python 3.11 but
  not a runner matrix.
- **Impact:** Portability is asserted without a clear compatibility target.
  Platform-specific path or temporary-file behavior could go untested.
- **Recommended correction:** Explicitly state the supported local platforms.
  If Windows is supported, include a Windows validation job or define a focused
  local test expectation in addition to the Ubuntu workflow.

## Review by requested area

| Area | Assessment |
| --- | --- |
| Missing requirements | Constructor coverage, exact source exclusions, and local-generation failure atomicity need clarification (DR-03, DR-04, DR-06). |
| Architecture complexity | Appropriate for the capstone. Logical responsibilities can remain in one small CLI module; no service or database is justified. |
| Security risks | AST parsing avoids source execution and CI is read-only. Markdown rendering, symlink boundaries, and dependency pinning need stronger definitions (DR-05, DR-06, DR-07). |
| Performance issues | Full scan and render are reasonable for the current scope; no target or benchmark is defined (DR-08). |
| Scalability concerns | Same full-scan trade-off as performance; defer incremental processing until measurements justify it (DR-08). |
| Error handling | Nonzero exits and actionable diagnostics are specified. Preserve existing generated docs on failed generation (DR-04). |
| Testability | Strong unit/integration strategy and traceability. Add fixtures for the approved docstring contract and resolve constructor scope before finalizing extraction tests (DR-03). |
| Maintainability | Simple component boundaries and standard-library choices are suitable. Avoid splitting modules until actual growth warrants it. |
| GitHub Actions reliability | Push/PR triggers, test/lint/check sequence, temporary output, and least privilege are specified. Tool pinning remains a recommendation (DR-07). |
| Documentation accuracy | The CI temporary-rendering behavior and repository-read-only boundary are now aligned across requirements and architecture. |

## Check against example findings

The examples supplied for this review were checked against the requirements
and architecture. They are mostly already specified controls, rather than new
gaps:

| Example finding | Review result |
| --- | --- |
| Missing docstrings — fail validation for public functions | Covered by FR-5 and the Documentation Validator's approved project contract; implementation tests remain to be added. |
| Syntax errors — report parser failures clearly | Covered by FR-8 and the error-handling design, which requires the file and location when available. |
| Non-deterministic output — stable ordering and formatting | Covered by NFR-1, the deterministic generator, and renderer tests. |
| Excessive directory scanning — exclude virtual environments | Virtual environments, tests, caches, and build output are excluded. Exact patterns and symlink handling remain open (DR-06). |
| Missing test coverage — parser and generator tests | Unit and integration coverage for the parser and generator is planned. This document-only review does not verify that those tests exist or pass. |

## Accepted residual risk

The requirements explicitly exclude body-only code changes from documentation
drift detection. A function's behavior can therefore change while its extracted
metadata and docstring remain identical. This is a deliberate scope boundary,
not an architecture defect; code review should remain responsible for keeping
behavioral documentation accurate.

## Approval gate

| Finding | Resolution status |
| --- | --- |
| DR-01 — Docstring completeness | **Resolved:** `requirements.md` and `architecture.md` define exact headings and entries: first non-empty summary paragraph, one single-line named parameter entry for each declared parameter, and a non-empty return description with exact text for `None`. Unit tests are planned against these rules. |
| DR-02 — CI generation behavior | **Resolved:** CI may render expected Markdown to a managed temporary location for comparison, but must not alter the working tree, commit, or push generated documentation. |
| DR-03 through DR-09 | **Open/deferred:** Medium and Low findings were not included in the approved High-severity correction scope and remain recommendations. |

No source code was changed. The Medium and Low recommendations remain unapplied.
