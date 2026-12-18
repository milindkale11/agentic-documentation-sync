# Changelog

## Unreleased

### Added

- Added an AST-based parser that extracts public function and method names,
  parameter and return annotations, and docstrings from Python source.
- Added deterministic Markdown API documentation generation, including
  signatures, parameter metadata, return types, and docstring summaries.
- Added documentation validation for required docstring sections and
  synchronization between Python source and generated Markdown.
- Added the `docsync generate` and `docsync check` CLI commands, with options
  for selecting the source directory and output file.
- Added unit tests for the parser, generator, and validator, and integration
  tests for CLI workflows including current and outdated documentation.
- Added a GitHub Actions workflow for Python 3.11 that runs Ruff lint and
  format checks, pytest with coverage, and documentation synchronization
  validation on pushes and pull requests targeting `main`.
- Added a VS Code agent plugin manifest and a repository-specific
  Documentation Sync agent profile.
- Added an SDLC Orchestrator custom agent and an SDLC review skill for
  requirements, implementation, verification, and pull-request workflows.
- Added reusable repository project instructions for Python, testing,
  documentation, security, and Git approval rules.
