# agentic-documentation-sync

Agentic SDLC capstone project for synchronizing Markdown API documentation
with Python source code.

## Project structure

```text
src/docsync/       Source package
tests/unit/        Unit tests
tests/integration/ Integration tests
examples/          Example Python API
docs/              Generated documentation
.github/workflows/ GitHub Actions workflows
```

## Development setup

Create a virtual environment and install the development tools:

```shell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -e ".[dev]"
```

Run the test and lint suites:

```shell
python -m pytest
python -m pytest --cov=docsync --cov-report=term-missing
python -m ruff check .
python -m ruff format --check .
```

Generate API documentation from in-scope Python files under the repository
root. Tests, virtual environments, and generated/build directories are
excluded. The generated document is `docs/API.md`:

```shell
docsync generate
```

Check that committed documentation is current without modifying files:

```shell
docsync check
```

## VS Code agent plugin

This repository includes a Copilot agent plugin with a Documentation Sync
agent. To install it in VS Code, enable `chat.plugins.enabled`, open **Chat:
Open Customizations**, choose **Plugins**, and add this repository from its Git
URL. Then select **Documentation Sync** in the agent picker.

Override the source directory or output file when needed:

```shell
docsync generate --source src/my_package --output docs/my_api.md
docsync check --source src/my_package --output docs/my_api.md
```
