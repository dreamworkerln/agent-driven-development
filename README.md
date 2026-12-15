# Agent-driven architecture and project development

Переносимая Markdown/Git-методология для людей и coding agents. Цель:
сохранять инженерную глубину и историю, загружать только нужный контекст,
переиспользовать существующие механизмы, различать намерение, реализацию
и проверку. Не привязана к языку, GUI, RTOS, Git-хостингу или CI.

## Текущее состояние

Историческая реализованная версия 0.1 (pilot) покрывает D1–D10.
Следующая версия в разработке: D1–D37, R10.1 и I1–I6.2 согласованы,
[P0 technical contracts](TECHNICAL_CONTRACTS.md) сохранены,
P1 — политики/шаблоны и навигация интегрированы. P2 — docs.py check и
общие Python helpers реализованы, 30 локальных тестов PASS (см. [VALIDATION](VALIDATION.md)).
P3 — tasks.py и task_model.py реализованы; 42/42 локальных тестов PASS.
P4 — reviews.py, review_model.py и общие межсистемные проверки реализованы;
54/54 локальных тестов PASS. P5 — общий evidence tooling реализован;
68/68 локальных тестов PASS на P5. P5.1 — Operational Documentation:
[TOOLING](starter/docs/development/TOOLING.md) и [PLAYBOOK](starter/docs/development/PLAYBOOK.md),
маршрутизация из AGENTS. Следующий шаг P6 — техническая проверка:
регрессии, интеграция, малые fixtures, независимый ИАР и исправления.
Натурные испытания workflows и миграция — P7, на IQScope в отдельной ветке
по отдельному заданию. Сопровождение методологии — As Needed, upstream-first;
см. [принятое уточнение](INTEGRATION_ANALYSIS.md#p6p7--пилот-и-сопровождение-as-needed-принято-2026-12-15).
Внешнее ревью импортирует агент вручную. Практическая приёмка впереди.

## Три подсистемы и общий evidence

| Область | Каноническая политика |
| --- | --- |
| Architecture Management | [DOCUMENTATION](starter/docs/development/DOCUMENTATION.md) |
| TODO Management | [TODO_MANAGEMENT_POLICY](starter/docs/development/TODO_MANAGEMENT_POLICY.md) |
| Review & Audit Management | [REVIEWER](starter/docs/development/REVIEWER.md), [REVIEW_MANAGEMENT_POLICY](starter/docs/development/REVIEW_MANAGEMENT_POLICY.md) |
| Общий workflow / DoD | [WORKFLOW](starter/docs/development/WORKFLOW.md) |
| Практические сценарии и CLI | [PLAYBOOK](starter/docs/development/PLAYBOOK.md), [TOOLING](starter/docs/development/TOOLING.md) |
| Evidence, эксперименты, внешние журналы | [EVIDENCE_POLICY](starter/docs/development/EVIDENCE_POLICY.md) |

## Как пользоваться

- [starter/](starter/README.md) — каркас, для существующего проекта образец,
  не перезаписывать его действующие файлы.
- [templates/](templates/README.md) — документы, TODO, REVIEW, внешние
  request/response, recipe/result и карта миграции.
- [MIGRATION](MIGRATION.md) — сохранение контрактов, ID, истории и evidence.
- [VALIDATION](VALIDATION.md) — текущие и целевые проверки.
- [REFERENCES](REFERENCES.md) — происхождение подхода и пределы исследований.

## Целевая структура (I6/I6.1/I6.2)

```text
project/
  AGENTS.md
  README.md
  ROADMAP.md
  PROGRESS.md
  TODO_INVENTORY.md
  REVIEW_INVENTORY.md           # только при активации
  docs/
    README.md
    ARCHITECTURE.md
    REQUIREMENTS.md
    GLOSSARY.md
    architecture/
      SYSTEM_MAP.md
      systems/
      specifications/
      contracts/
    adr/
    requirements/
    formats/
    references/
    development/                # policies, workflow, build/testing/performance
  todos/
    TODO_NNN_NAME/
      TODO.md
      experiments/              # optional, reproducible recipe
      evidence/                 # optional, compact results
    archive/
  reviews/
    REVIEW_NNN_NAME/
      REVIEW.md
      evidence/                 # optional, compact evidence
    archive/
  tools/
    docs.py                     # implemented in P2
    tasks.py                    # implemented P3/P5
    reviews.py                  # implemented P4/P5
  <source / tests>
journal_of_experiments/          # outside Git, actual runs/logs
journal_of_reviews/              # outside Git, original packages
```

Дерево показывает назначение; не создавать пустые каталоги, фиктивные
записи или REVIEW_INVENTORY без активации. L2/L3 логические, могут
совмещаться в одном документе. Один каталог на каждую задачу/ревью.
В Git остаются канонические records, versioned experiment recipe и
компактный result. Внешние журналы могут находиться в другом согласованном
месте, не входят в Git clone.

## Разработка самой методологии

Правила: [AGENTS](AGENTS.md). Состояние: [PROGRESS](PROGRESS.md),
[ROADMAP](ROADMAP.md). Канонические design records и основания:
[TODO design](TASK_MANAGEMENT_DESIGN.md), [Review design](REVIEW_MANAGEMENT_DESIGN.md),
[Integration analysis](INTEGRATION_ANALYSIS.md), [Technical contracts](TECHNICAL_CONTRACTS.md).
[HANDOFF](HANDOFF.md) сохраняет исторический контекст, не заменяет актуальные
решения. Все значимые согласования сохранять в репозитории; не требуется
история чата. Пока обычное редактирование, bootstrap после пригодной версии.

## Границы пилота

Универсальная методология не отменяет проектные разрешения, принятые
контракты, CI/анализаторы и аппаратные ограничения. До внедрения проверить
шаблон и согласовать конкретный проектный workflow. Не переносить фиктивные
результаты или placeholders. IQScope — первый пилот после P6, затем
доработка и bootstrap; LoRa Chatter — по отдельному заданию с сохранением
ID и evidence. Само наличие каркаса не доказывает эффективность navigation
или корректность реализации. Продуктовые репозитории не изменять по одному
только заданию разработки методологии.
