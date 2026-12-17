# Implementation Plan: Automated Documentation Sync

## Plan basis

This plan follows the current requirements and architecture and accounts for
the open items in `design-review.md`.

- **Resolved:** DR-01 defines the complete-docstring contract.
- **Must resolve before implementation:** DR-02 source scope, documentation
  destination, exclusions, and symlink policy; DR-03 public API boundary.
- **Decision required before affected work:** DR-04 local-write failure
  safety; DR-05 Markdown rendering policy; DR-06 tool/action version policy;
  DR-07 supported platform coverage.
- **Deferred unless measurements justify it:** DR-08 performance targets or
  incremental scanning.

The plan assumes the existing CLI, tests, documentation, and workflow will be
reviewed and extended where possible. It does not presume new dependencies or
new module boundaries. The documentation output path is deliberately left
unfixed until Task T01 resolves it.

## Dependency overview

```text
T01 Scope decisions ──┬──> T03 Baseline review ──> T04 Source scanner
                      │                            └──> T05 AST extraction
T02 Remaining design ─┘                                  ├──> T06 Completeness validation
                                                         └──> T07 Markdown rendering
T04 + T05 + T06 + T07 ──> T08 Local generation ──> T09 Check mode
T06 + T07 + T09 ──> T10 Integration tests
T08 ──> T11 Generated docs and usage docs
T09 + T10 + T02 ──> T12 GitHub Actions
T11 + T12 ──> T13 Final acceptance and cross-platform verification
```

Tasks T01 and T02 are decision gates. Do not begin implementation tasks that
depend on unresolved choices; update the requirements, architecture, and
design-review status if a decision changes scope.

### Task and dependency summary

| Task | Description | Dependencies |
| --- | --- | --- |
| T01 | Resolve source scope and API boundaries | None |
| T02 | Decide remaining design-review recommendations | None |
| T03 | Audit existing implementation and establish baseline | T01, T02 |
| T04 | Implement and test Python source discovery | T01, T03 |
| T05 | Implement and test AST API extraction | T04 |
| T06 | Implement and test docstring completeness validation | T05 |
| T07 | Implement deterministic Markdown rendering | T02, T05 |
| T08 | Complete local generation command | T04, T05, T06, T07 |
| T09 | Implement read-only documentation check mode | T08 |
| T10 | Add end-to-end integration coverage | T06, T07, T08, T09 |
| T11 | Regenerate committed API documentation and document usage | T08, T09 |
| T12 | Configure GitHub Actions validation | T02, T09, T10 |
| T13 | Run final acceptance and supported-platform verification | T10, T11, T12 |

## Tasks

### T01 — Resolve source scope and API boundaries

1. **Task ID:** T01
2. **Task description:** Confirm the source root, excluded directories,
   symlink policy, Markdown destination, and which Python definitions are
   public API. Resolve DR-02 and DR-03 without expanding the approved scope.
3. **Priority:** P1 — blocks reliable discovery, extraction, and freshness
   checks.
4. **Dependencies:** None.
5. **Expected files:** `requirements.md`, `architecture.md`,
   `design-review.md`; repository configuration only if an existing
   convention requires a change.
6. **Acceptance criteria:**
   - Source inclusion/exclusion rules are explicit and shared by local and CI
     modes.
   - The symlink boundary and public/private definition rules are documented.
   - A single Markdown output destination is agreed.
   - DR-02 and DR-03 statuses reflect the decisions.
7. **Testing requirements:** No code tests. Review the decisions against
   representative repository paths and Python definitions; add examples to
   requirements if needed.
8. **Estimated effort:** 1–2 hours, excluding decision turnaround.
9. **Blockers:** Requires product/technical owner decisions on currently open
   scope questions.

### T02 — Decide remaining design-review recommendations

1. **Task ID:** T02
2. **Task description:** Approve or explicitly defer DR-04 atomic local
   generation, DR-05 docstring-to-Markdown rendering policy, DR-06 CI/tool
   version control, and DR-07 supported-platform coverage. Keep the capstone
   dependency-light.
3. **Priority:** P2 — required before implementing the affected behavior.
4. **Dependencies:** None; may proceed in parallel with T01.
5. **Expected files:** `requirements.md`, `architecture.md`,
   `design-review.md`; existing dependency/CI configuration if version policy
   requires it.
6. **Acceptance criteria:**
   - Each recommendation is approved, deferred with rationale, or rejected.
   - Approved behavior is documented consistently.
   - Dependency or action pinning does not introduce unnecessary packages or
     permissions.
7. **Testing requirements:** No code tests. Review the selected policy against
   Windows local use and the chosen GitHub Actions runner.
8. **Estimated effort:** 1–2 hours, excluding decision turnaround.
9. **Blockers:** Human decision is required; do not silently assume a
   rendering or atomic-write policy.

### T03 — Audit the existing implementation and establish baseline

1. **Task ID:** T03
2. **Task description:** Compare the existing CLI, tests, generated Markdown,
   README instructions, and workflow with the decisions from T01/T02 and
   requirements AC-1 through AC-11. Record gaps before changing code.
3. **Priority:** P1.
4. **Dependencies:** T01 and T02.
5. **Expected files:** Inspect `docsync.py`, `tests/test_docsync.py`,
   configured API Markdown, `README.md`, `.github/workflows/`, and existing
   Python/tool configuration. No changes expected from this audit alone.
6. **Acceptance criteria:**
   - Every requirement and approved review correction is mapped to existing
     behavior or a planned implementation task.
   - Existing relevant tests and checks are run and their baseline results
     recorded.
   - Unrelated pre-existing failures are identified rather than silently
     attributed to this work.
7. **Testing requirements:** Run the existing focused pytest, Ruff, and
   documentation-check commands, if available; do not alter code to make the
   baseline pass.
8. **Estimated effort:** 2–4 hours.
9. **Blockers:** T01/T02 decisions; existing commands or test configuration
   may need to be identified from repository conventions.

### T04 — Implement and test Python source discovery

1. **Task ID:** T04
2. **Task description:** Implement deterministic source discovery using the
   approved root, exclusions, and symlink policy.
3. **Priority:** P1.
4. **Dependencies:** T01 and T03.
5. **Expected files:** `docsync.py`; `tests/test_docsync.py` or existing
   scanner test module.
6. **Acceptance criteria:**
   - In-scope Python files are included in stable order.
   - Approved excluded directories, including virtual environments, are
     skipped.
   - Symlinks follow the approved policy and cannot escape the approved source
     boundary.
   - Discovery reports unreadable or invalid paths rather than silently
     treating them as successfully scanned.
7. **Testing requirements:** Unit tests for inclusion, exclusions, stable
   ordering, symlinks, and relevant filesystem errors.
8. **Estimated effort:** 3–5 hours.
9. **Blockers:** Exact source and symlink rules from T01.

### T05 — Implement and test AST API extraction

1. **Task ID:** T05
2. **Task description:** Extract public API records from discovered Python
   files with `ast`, without importing or executing them.
3. **Priority:** P1.
4. **Dependencies:** T04.
5. **Expected files:** `docsync.py`; `tests/test_docsync.py` or existing
   extractor test module.
6. **Acceptance criteria:**
   - Records contain function name, parameters, available return annotation,
     docstring, and source location.
   - Missing return annotations are represented as absent, not inferred.
   - Public/private and function-definition boundaries follow T01 decisions.
   - Syntax errors identify the source path and line where available, and
     result in failure.
7. **Testing requirements:** Unit tests for positional, keyword-only,
   variadic, annotated/unannotated, documented/undocumented, and approved
   public/private definition cases; syntax-error test.
8. **Estimated effort:** 4–6 hours.
9. **Blockers:** T01 public API boundary; scanner from T04.

### T06 — Implement and test docstring completeness validation

1. **Task ID:** T06
2. **Task description:** Enforce the approved FR-3 contract for public
   functions and report each missing contract element clearly.
3. **Priority:** P1.
4. **Dependencies:** T05.
5. **Expected files:** `docsync.py`; `tests/test_docsync.py` or existing
   validator test module.
6. **Acceptance criteria:**
   - A non-empty first paragraph is required as the summary.
   - When parameters exist, there is one non-empty `name: description` entry
     per parameter in signature order, including `self`/`cls` and the agreed
     variadic naming rule.
   - A non-empty `Returns:` description is required; the exact `None` return
     description is enforced for functions annotated as returning `None`.
   - Heading case/order and private-function exclusion match FR-3.
   - Diagnostics identify the function and missing or invalid element.
7. **Testing requirements:** Focused positive/negative unit tests for every
   FR-3 and AC-4 rule, including duplicate/missing/out-of-order parameter
   entries and multiple failures in one run.
8. **Estimated effort:** 4–6 hours.
9. **Blockers:** T05 extraction records; any ambiguity found in FR-3 must be
   resolved before implementation.

### T07 — Implement deterministic Markdown rendering

1. **Task ID:** T07
2. **Task description:** Render extracted API records into the approved
   Markdown layout with stable ordering and the approved handling of
   docstring content.
3. **Priority:** P1.
4. **Dependencies:** T05 and T02.
5. **Expected files:** `docsync.py`; `tests/test_docsync.py` or existing
   renderer test module.
6. **Acceptance criteria:**
   - Output includes public function names, parameters, available return
     annotations, and docstrings.
   - Unchanged records produce byte-identical Markdown.
   - Docstrings are represented according to the agreed safe formatting
     policy.
   - Rendering does not modify source files.
7. **Testing requirements:** Unit tests for all rendered metadata, ordering,
   missing annotations, empty inputs, Markdown delimiters, and byte-identical
   repeated renders.
8. **Estimated effort:** 3–5 hours.
9. **Blockers:** T02 Markdown rendering policy; T05 extracted-record shape.

### T08 — Complete local generation command

1. **Task ID:** T08
2. **Task description:** Wire source discovery, extraction, completeness
   validation, and rendering into the local generation command. Apply the
   approved destination and write-failure behavior.
3. **Priority:** P1.
4. **Dependencies:** T04, T05, T06, and T07.
5. **Expected files:** `docsync.py`; `tests/test_docsync.py`; configured
   Markdown output file (for example `docs/API.md` only if selected in T01).
6. **Acceptance criteria:**
   - One documented local command generates or updates the configured output.
   - Invalid source or incomplete public docstrings fail clearly and do not
     report success.
   - Only the configured documentation destination is modified.
   - If T02 approves atomic writes, a failed write preserves the previous
     output.
7. **Testing requirements:** CLI tests for successful generation, parse and
   completeness failure exit statuses, unchanged source files, restricted
   file modifications, and the approved failure-atomicity behavior.
8. **Estimated effort:** 3–5 hours.
9. **Blockers:** All component tasks; output path from T01; write behavior
   decision from T02.

### T09 — Implement read-only documentation check mode

1. **Task ID:** T09
2. **Task description:** Generate expected Markdown in a managed temporary
   location and compare it with committed documentation without modifying the
   repository.
3. **Priority:** P1.
4. **Dependencies:** T08.
5. **Expected files:** `docsync.py`; `tests/test_docsync.py`.
6. **Acceptance criteria:**
   - Matching committed output passes.
   - Missing or stale output fails with a clear path and regeneration
     instruction.
   - Parse and completeness failures propagate as failures.
   - Temporary output is cleaned up and the checkout remains unchanged.
7. **Testing requirements:** Tests for match, drift, missing file, validation
   errors, temporary-file cleanup, nonzero exits, and repository immutability.
8. **Estimated effort:** 3–5 hours.
9. **Blockers:** T08 generate pipeline and the output path selected in T01.

### T10 — Add end-to-end integration coverage

1. **Task ID:** T10
2. **Task description:** Verify the complete generation and check workflow
   against isolated temporary source trees.
3. **Priority:** P1.
4. **Dependencies:** T06, T07, T08, and T09.
5. **Expected files:** `tests/test_docsync.py` or a focused integration test
   module under `tests/`.
6. **Acceptance criteria:**
   - A complete API fixture generates documentation and passes check mode.
   - Changing extracted API metadata makes check mode fail until docs are
     regenerated.
   - Incomplete docstrings and syntax errors fail with actionable context.
   - Check mode leaves source and committed documentation unchanged.
7. **Testing requirements:** pytest integration tests using temporary
   repositories and filesystem fixtures; tests are isolated and deterministic.
8. **Estimated effort:** 3–5 hours.
9. **Blockers:** Working generate and check commands; settled contract from
   T01/T02.

### T11 — Regenerate committed API documentation and document usage

1. **Task ID:** T11
2. **Task description:** Generate the committed API Markdown using the local
   command and document how contributors regenerate and validate it.
3. **Priority:** P2.
4. **Dependencies:** T08 and T09.
5. **Expected files:** Configured API Markdown destination; `README.md` or the
   repository's established usage documentation.
6. **Acceptance criteria:**
   - Generated output matches current in-scope source.
   - Documentation includes local generation and check commands, expected
     output location, and how to resolve stale-doc failures.
   - No unrelated documentation is changed.
7. **Testing requirements:** Run generation followed by check mode; review the
   generated Markdown for deterministic ordering and readability.
8. **Estimated effort:** 2–3 hours.
9. **Blockers:** Stable generator and destination from T01/T08.

### T12 — Configure GitHub Actions validation

1. **Task ID:** T12
2. **Task description:** Configure GitHub Actions to run the approved lint,
   pytest, and documentation-check commands without committing generated
   documentation.
3. **Priority:** P1.
4. **Dependencies:** T02, T09, and T10.
5. **Expected files:** `.github/workflows/documentation.yml` or the
   repository's existing workflow; existing tool-version configuration if
   required by T02.
6. **Acceptance criteria:**
   - Workflow triggers follow the approved push/pull-request policy.
   - Ruff, pytest, and documentation check run on the supported Python
     runtime.
   - Any failed step fails the workflow.
   - Workflow permissions are read-only; CI does not modify, commit, or push
     generated docs.
   - Action and tool versions follow the approved repository policy.
7. **Testing requirements:** Validate workflow syntax and run equivalent
   commands locally. Confirm the check command leaves the working tree clean.
8. **Estimated effort:** 2–4 hours.
9. **Blockers:** T02 version/platform decisions and T09/T10 command/test
   readiness.

### T13 — Run final acceptance and supported-platform verification

1. **Task ID:** T13
2. **Task description:** Verify the implementation against AC-1 through AC-11,
   the approved architecture, and the design-review resolution status.
3. **Priority:** P1.
4. **Dependencies:** T10, T11, and T12.
5. **Expected files:** No source changes expected; update
   `design-review.md` only if a finding's status changes or new evidence
   requires it.
6. **Acceptance criteria:**
   - Every acceptance criterion has a passing test, command, or workflow check.
   - The final diff contains only scoped implementation, test, generated-doc,
     configuration, and usage-documentation changes.
   - All Critical/High findings are resolved; remaining Medium/Low items are
     recorded as approved, deferred, or open.
   - No CI step writes or commits generated documentation.
7. **Testing requirements:** Run pytest, Ruff, local generation, check mode,
   and the relevant CI workflow checks. Exercise all platforms approved in
   T02; record any runner limitation.
8. **Estimated effort:** 2–4 hours, excluding CI queue time.
9. **Blockers:** All implementation tasks and access to the selected CI
   runners.

## Estimate summary

Estimated active effort is approximately **33–56 person-hours**, excluding
decision turnaround and CI queue time. T01/T02 are decision gates; unresolved
scope decisions can delay all dependent implementation tasks.

## Explicitly out of scope

- Implementing any code as part of this planning task.
- Adding another language, output format, runtime service, database, or
  automatic CI commit behavior.
- Incremental scanning or performance optimization before measurement
  demonstrates a need.
- Resolving open design decisions by assumption; the owner must decide or
  explicitly defer them.

## Implementation status

- T01–T02: Completed; the source scope, API boundary, output path, symlinks,
  atomic writes, Markdown policy, CI version policy, and platform coverage are
  recorded in the requirements and architecture.
- T03: Completed against the existing repository baseline.
- T04–T10: Implemented and covered by focused and integration-style pytest
  tests.
- T11: Completed; `docs/API.md` and README usage documentation are updated.
- T12: Completed; the GitHub Actions workflow is pinned and read-only.
- T13: Local final validation completed with pytest, Ruff, generation, and
  check mode. GitHub-hosted runner execution remains CI's verification step.
