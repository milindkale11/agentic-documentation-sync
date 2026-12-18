---
name: sdlc-review
description: Reviews implementation quality before PR creation.
---

# SDLC Review Skill

Read:

- `requirements.md`
- `architecture.md`
- `impl-plan.md`
- Implementation files
- Test files

Review the following:

1. Correctness against requirements.
2. Security and secret handling.
3. API failures and missing-file handling.
4. Happy-path and edge-case tests.
5. Code clarity.
6. Duplicate logic.
7. Vulnerable dependencies.

Report each finding with:

- File
- Severity
- Description
- Recommended correction

Do not modify code before approval.

After approval, implement fixes and rerun tests.
