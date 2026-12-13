# Review & Audit Management — D28 и далее

Статус: проект дополнения к универсальной методологии, включение подсистемы
принято владельцем 2026-12-13. D1–D10 реализованы в starter 0.1; D11–D27
концептуально согласованы, реализация впереди. Этот документ — каноническая
запись дальнейших согласований Review Management, пока не действующая policy
целевого проекта. Исторический контекст и изученные источники — в
[TASK_MANAGEMENT_DESIGN.md](TASK_MANAGEMENT_DESIGN.md), дополнение 2026-12-13.
Реализация после согласования обеих подсистем; пилотные проекты не изменять.

## Реестр направлений

D28 принят. D29–D37 — предложенные номера и темы, не утверждённые контракты.

| ID | Согласование | Тема | Статус |
| --- | --- | --- | --- |
| D28 | R1 | Repository-native Review Management | Принято 2026-12-13 |
| D29 | R2 | Independent Reviewer Operating Contract | Предложено |
| D30 | R3 | Implementation Engineering Audit (ИАР) | Предложено |
| D31 | R4 | REVIEW-ID и JSON metadata | Предложено |
| D32 | R5 | Review Status и Verdict | Предложено |
| D33 | R6 | Findings, severity, confidence | Предложено |
| D34 | R7 | Finding Triage и связь с TODO | Предложено |
| D35 | R8 | Review Evidence и внешние журналы прогонов | Предложено |
| D36 | R9 | Re-review, история, архивирование | Предложено |
| D37 | R10 | REVIEW_INVENTORY, CLI и проверки целостности | Предложено |

## R1 / D28 — структура и каноническая ответственность

**Принято владельцем 2026-12-13.** Review & Audit Management — самостоятельная
подсистема наряду с Architecture Management и TODO Management. Ревью оценивает
конкретное состояние, TODO описывает работу по его изменению, нормативная
архитектура описывает требуемое поведение. Ревью не заменяет спецификацию,
не становится вторым backlog и не изменяет нормативный контракт само по себе.

Целевое дополнение к структуре D1–D27:

```text
project/
  AGENTS.md
  ROADMAP.md
  PROGRESS.md
  TODO_INVENTORY.md
  REVIEW_INVENTORY.md
  docs/
    development/
      DOCUMENTATION.md
      WORKFLOW.md
      TODO_MANAGEMENT_POLICY.md
      REVIEW_MANAGEMENT_POLICY.md
      REVIEWER.md
  todos/
    TODO_NNN_*.md
    evidence/
    archive/
  reviews/
    REVIEW_NNN_*.md
    evidence/
    archive/
  tools/
    check_docs.py
    tasks.py
    <review tooling>
```

| Артефакт | Каноническая ответственность |
| --- | --- |
| AGENTS.md | Общие правила, разрешения, маршрутизация агентов |
| docs/development/REVIEWER.md | Инженерная методика и role-specific contract |
| docs/development/REVIEW_MANAGEMENT_POLICY.md | Правила хранения и обработки результатов |
| REVIEW_INVENTORY.md | Компактный реестр ревью; детали формирования R10 |
| reviews/REVIEW_NNN_*.md | Канонический отчёт конкретного ревью |
| reviews/evidence/ | Доказательства выводов; допустим внешний storage |
| reviews/archive/ | Исторические отчёты; детали архивирования R9 |
| todos/ | Работы по устранению findings |

Ревью может охватывать задачу, diff, подсистему, контракт, архитектуру,
качество тестирования или весь проект. Отношение REVIEW ↔ TODO many-to-many;
ревью не обязано иметь TODO. Evidence может находиться вне репозитория
согласно №8–9 TODO Management; один артефакт не копировать без необходимости.

Progressive Disclosure: AGENTS → REVIEWER → REVIEW_MANAGEMENT_POLICY →
применимые architecture/TODO → исходники/diff/tests/evidence → report.
Историю предыдущих ревью загружать по релевантности (например re-review или
регрессия), а не всю автоматически. Не требовать пустых каталогов, фиктивных
записей или активации Review Management в проекте, которому это пока не нужно;
политика и шаблоны доступны в универсальной методологии.

Запрос review сам по себе не разрешает исправление исходников, изменение
архитектурных контрактов, создание/закрытие TODO, commit/push, hardware
runs вне разрешений, удаление evidence или переписывание исторических
выводов. Сохранение самого отчёта и обновление реестра — review output,
кроме явного chat-only/read-only режима; публикация остаётся отдельной
операцией по правилам проекта.

Обоснование: независимое ревью может выявлять нарушения, выходящие за
рамки одной задачи; отдельная каноническая запись сохраняет происхождение
выводов и позволяет переиспользовать evidence без дублирования TODO.
Разделение методики проверки и управления записями уменьшает контекст и
не смешивает инженерное суждение с административными статусами.

Связанные будущие контракты: REVIEWER.md, REVIEW_MANAGEMENT_POLICY.md,
REVIEW template, REVIEW_INVENTORY, AGENTS/workflow, check_docs.py и
инструментарий, migration/validation/tests. Реализация не начата.
Открыто: R2–R10, точные metadata/ID, findings/triage, verdict, evidence,
re-review/archive и CLI. Следующее согласование R2 / D29 — универсальный
контракт независимого reviewer; использовать опыт Chatter, отделить
embedded/RF специфику от общих инженерных принципов.
