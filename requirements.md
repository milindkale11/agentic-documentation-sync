# Requirements: Automated Documentation Synchronization

## Project objective

Keep Python API documentation accurate and current by generating Markdown from
source code and validating the committed documentation in continuous
integration.

## User story

As a software developer, I want API documentation to stay synchronized with
Python source code, so that developers can always access accurate and up-to-date
documentation.

## Scope and decisions

- Support Python only for the first version. Scan Python files throughout the
  repository, excluding tests, virtual environments, caches, and build output.
- Document public module-level functions and public methods on public classes.
  Exclude private (leading underscore) and nested definitions.
- Generate Markdown.
- Changes to extracted API metadata make the generated documentation stale.
  Body-only source changes that do not alter extracted metadata do not, by
  themselves, make the documentation stale.
- Developers generate documentation locally in `docs/API.md` and commit the
  generated file.
- CI validates that committed documentation is current; it does not generate,
  commit, or push documentation changes. A stale-documentation check fails with
  a clear error message.
- Run the workflow for pushes and pull requests on all branches.
- Support Python 3.11 or newer.

## Ambiguities and resolutions

- **Meaning of source changes:** Resolved as changes to extracted API metadata.
  Body-only changes do not make the generated documentation stale.
- **Documented API boundary:** Resolved as public module-level functions and
  public methods on public classes; private and nested definitions are
  excluded.
- **Completeness:** Public functions and public class methods need complete
  docstrings, as well as parameter and return type annotations. A complete
  docstring has a summary, documentation for every parameter, and documentation
  for the return value. Private definitions may be excluded.
- **Docstring format:** No specific docstring convention is required. The exact
  method for automatically identifying parameter and return descriptions
  without requiring a convention remains an implementation detail to resolve
  before implementation.
- **CI behavior:** Resolved as validation-only. Developers regenerate and
  commit documentation; CI does not modify the repository.
- **Workflow triggers:** Resolved as pushes and pull requests on all branches.
- **Output and runtime:** Resolved as `docs/API.md` and Python 3.11 or newer.
- **Unspecified quality targets:** The story defines no performance, repository
  size, or availability targets; no numeric targets are added here.

## Functional requirements

### FR-1: Discover Python source

The system shall find in-scope Python source files in the repository while
excluding test, virtual-environment, cache, and build-output directories.

### FR-2: Extract API information

For each in-scope public module-level function and public method on a public
class, the system shall extract:

- The function or method name.
- Parameter names and available type annotations.
- The return type annotation, when present.
- The function or method docstring, when present.

Private (leading underscore) and nested function definitions are outside the
documented API. Python is the only supported source language for the first
version.

### FR-3: Generate Markdown

Developers shall be able to generate `docs/API.md` locally from the extracted
API information. Generation shall produce repeatable output for unchanged
source.

### FR-4: Detect stale documentation

The system shall compare the checked-in Markdown with the expected generated
content. It shall identify missing or outdated documentation and return a
nonzero exit status when a difference is found.

Only changes that affect the extracted API information are required to make the
generated Markdown differ. A change to a function body alone is not required to
make the documentation stale.

### FR-5: Validate completeness

An in-scope public function or method is complete when it has:

- A docstring with a summary, documentation for every parameter, and
  documentation for the return value.
- A type annotation for each parameter except `self` and `cls`.
- A return type annotation.

The system shall report each completeness failure and return a nonzero exit
status. Private functions may be excluded. No particular docstring format is
required; the automated completeness check shall not require a Google, NumPy,
or other named docstring convention.

### FR-6: Run automatically in GitHub Actions

On each push and pull request, the workflow shall run the automated tests and
documentation validation. Any failed validation shall fail the workflow job.
The workflow shall fail with a clear error when committed documentation is
outdated. It shall not generate, commit, or push documentation changes.

### FR-7: Provide automated tests

The project shall include pytest unit and integration tests covering API
extraction, Markdown generation, completeness validation, stale-document
detection, and validation failures.

### FR-8: Report failures clearly

For syntax or source-reading errors, the system shall identify the affected
file and the location when available. For completeness errors, it shall identify
the affected function or method and missing information. For stale
documentation, it shall identify the generated file, fail validation, and give
the local regeneration command.

## Non-functional requirements

### NFR-1: Determinism

Generating documentation twice from unchanged source shall produce byte-for-byte
identical Markdown.

### NFR-2: Language and compatibility

The first version shall process Python only. The tool shall run on Python 3.11
or newer, including the GitHub Actions environment, and generate Markdown.

### NFR-3: Portability

File discovery, generation, and validation shall work on supported developer
platforms and the GitHub Actions runner.

### NFR-4: Maintainability

The implementation shall use the repository's Python, pytest, GitHub Actions,
Markdown, and Ruff conventions. Avoid adding dependencies unless a requirement
or demonstrated need justifies them.

### NFR-5: Actionable failure behavior

Validation failures shall be visible in command output and shall not be reported
as successful runs.

Performance targets, availability targets, and limits on repository size are not
specified by the user story.

## Measurable acceptance criteria

1. **Source discovery:** A Python file in the agreed scope is considered by
   validation; Python files under excluded test, virtual-environment, cache, or
   build-output directories are not considered.
2. **Extraction:** For each in-scope public function or method, generated
   Markdown contains its name, parameter names and available annotations, return
   annotation when present, and docstring when present.
3. **Generation:** Running the generator twice without source changes produces
   byte-identical `docs/API.md`.
4. **Drift detection:** Changing an in-scope function or method name,
   parameter, annotation, or docstring makes the documentation check fail with a
   nonzero exit status until the generated Markdown is updated.
5. **Body-only changes:** Changing only a function body while leaving the
   extracted API metadata unchanged does not, by itself, cause documentation
   drift.
6. **Completeness:** A public function or method whose docstring lacks a
   summary, documentation for any parameter, or documentation for its return
   value causes validation to fail. Missing parameter annotations for `self`
   and `cls` do not cause failure; other missing parameter or return
   annotations cause validation to fail.
7. **Failure reporting:** Parse errors include the source file and line when
   available; completeness errors identify the function or method and missing
   docstring or annotation information; stale-documentation errors identify
   `docs/API.md`, fail CI with a nonzero status, and provide the local
   regeneration command.
8. **Automation:** GitHub Actions runs tests and documentation validation on
   pushes and pull requests for all branches, and a failure in either check
   fails the job.
9. **Tests:** Pytest includes unit and integration coverage for extraction,
   generation, completeness, stale-document detection, and error reporting.

## Assumptions and dependencies

- The repository checkout contains all Python source to be scanned.
- Automated validation can identify docstring summaries, parameter
  documentation, and return documentation without requiring a named docstring
  format. The exact recognition rules must be verified before implementation.
- API documentation is generated from source metadata and compared with the
  checked-in Markdown; the system does not infer behavioral changes from
  function bodies.
- Python 3.11 or newer is available in local and CI environments.
- Pytest and Ruff are available for the project's validation workflow.
- GitHub Actions is enabled for the repository.

## Out of scope

- Supporting languages other than Python in the first version.
- Automatically committing or pushing generated documentation from CI.
- Documenting private or nested functions.
- Determining whether a function's behavior changed based only on its body.
