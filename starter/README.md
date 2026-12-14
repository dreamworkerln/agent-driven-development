# Project starter

Каркас целевого проекта. Заполнить проектные сведения в [AGENTS.md](AGENTS.md),
[ROADMAP.md](ROADMAP.md), [PROGRESS.md](PROGRESS.md) и [документации](docs/README.md).
Это не пример уже реализованного продукта. Для существующего проекта применять
через инвентаризацию и миграцию, а не перезаписывать файлы.

## Navigation

- Architecture: [SYSTEM_MAP](docs/architecture/SYSTEM_MAP.md),
  [documentation policy](docs/development/DOCUMENTATION.md).
- Tasks: [TODO_INVENTORY](TODO_INVENTORY.md),
  [TODO policy](docs/development/TODO_MANAGEMENT_POLICY.md).
- Reviews (optional): [REVIEWER](docs/development/REVIEWER.md),
  [review policy](docs/development/REVIEW_MANAGEMENT_POLICY.md).
  REVIEW_INVENTORY.md создаётся при активации, не заранее.
- Workflow / DoD: [WORKFLOW](docs/development/WORKFLOW.md).
- Evidence: [EVIDENCE_POLICY](docs/development/EVIDENCE_POLICY.md).
  Full runs and original review packages stay outside Git.

## Tooling status

Development snapshot after P1: policies/templates of the target revision are
integrated; implementation and full validation remain pending. Existing tools/check_docs.py remains the 0.1 checker.
Target tools/docs.py check, tasks.py and reviews.py are specified but not
yet implemented; do not claim new checks passed or adopt this unfinished
snapshot as an accepted release. Fill real project permissions and tool
configuration before use.
