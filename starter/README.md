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

Development snapshot after P4: documentation, TODO and REVIEW checkers,
shared Python helpers, task scheduling and both inventories implemented.
Run from the project root:

```sh
python3 tools/docs.py check
python3 tools/tasks.py check
python3 tools/reviews.py check
```

Python 3.9+ standard library; the old check_docs.py name is retired.
Review activation is optional; reviews.py index explicitly creates a missing
inventory. Task/review evidence commands list references but return SKIPPED
(exit 2) until P5 implements availability/hash checking. P5 evidence locators
and P6 integration/independent review remain pending. External review exchange
is an authorized manual workflow, not an implemented archive importer.
Do not treat this snapshot as an accepted release. Fill real project
permissions and configuration before use.
