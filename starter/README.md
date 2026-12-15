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
- Operational workflows: [PLAYBOOK](docs/development/PLAYBOOK.md).
- CLI guide: [TOOLING](docs/development/TOOLING.md).
- Evidence: [EVIDENCE_POLICY](docs/development/EVIDENCE_POLICY.md).
  Full runs and original review packages stay outside Git.

## Tooling status

Development snapshot after P5.1: documentation, TODO and REVIEW checkers,
shared Python helpers, task scheduling, inventories and evidence checks implemented.
Run from the project root:

```sh
python3 tools/docs.py check
python3 tools/tasks.py check
python3 tools/reviews.py check
```

Python 3.9+ standard library; the old check_docs.py name is retired.
Review activation is optional; reviews.py index explicitly creates a missing
inventory. Ordinary task/review checks validate locator structure without opening
external journals. Use tasks.py evidence TODO_ID or reviews.py evidence REVIEW_ID
for selected artifacts; add --hash to stream size/SHA-256 checks.
P6 technical integration/independent review and P7 real-project workflow validation remain pending. External review exchange
is an authorized manual workflow, not an implemented archive importer.
Do not treat this snapshot as an accepted release. Fill real project
permissions and configuration before use.
