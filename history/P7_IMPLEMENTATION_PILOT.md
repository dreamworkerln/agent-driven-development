# P7 — порядок проверок и внедрение в IQScope

Исторические выдержки из [технического контракта](../TECHNICAL_CONTRACTS.md#117-migration-and-compatibility).
Разрешения относятся к указанным этапам. Результаты пилота — в [отчёте IQScope](IQSCOPE_P7_REPORT.md).

## Решение о начале реализации

Technical baseline Accepted; staged implementation starts with P7.1 per owner continuation. No CI, independent agent trials or IQScope product work authorized by this decision.

Execution-order checkpoint 2026-12-16: owner authorized saving P7.1–P7.5
candidates before running their final checks. This defers gates, not waives them.
After explicit permission validate the exact integrated candidate against all
slice requirements and the existing P0–P6 suite before starting behavioral
trials or independent acceptance. No checker/tests/CI/agent runs until permitted.
See [VALIDATION](../VALIDATION.md) for the actual status and next execution plan.

## Задание на перенос P7.7

IQScope: get exact published baseline through GDI, preserve work/branch and
read-only before mutation; inventory actual L1/2/3, source/test paths,
active/archive TODO, ADRs, reviews/evidence and project-specific policies;
compare upstream vs downstream before updating. Confirm ID allocations,
map conversion, old statuses/scope, typed links, normative routes, actual
existing mechanisms (WF-21), historical metadata treatment, no fabricated
results. Use existing MIGRATION_MAP, not a new migration service. Record
baseline SHA, file mapping, semantic diffs, migration of legacy CLOSED only
from baseline, unresolved ambiguities/permissions. Preserve all old AC, gate
results, historical identities, evidence/journal locators and user changes;
no product edits or CI without separate authority. Independent review of
migration delta, no automatic closure. For IQScope local README change and
other-agent changes, inspect actual checkout/base and reconcile explicitly
before publication; do not overwrite or assume prior changes survived.
Universal defects back to upstream As Needed, transfer verified fix.

Состояние и результаты пилота записывали в IQSCOPE_P7_REPORT.md.
Продуктовую задачу IQScope и доступность независимого ревьюера требовалось подтвердить отдельно.

## План переноса архитектурных решений и приёмки P7

Выдержки из [решений ACOV-01–10](../ARCHITECTURE_COVERAGE_DESIGN.md).
Ниже приведены условия и планы на момент согласования. Для работы в целевом
проекте требуются отдельные полномочия.

Обязательны четыре уровня проверки: (1) структурная валидация документов,
схем, ссылок и метаданных; (2) регрессионные испытания инструментов;
(3) испытания наблюдаемого поведения агентов; (4) практическая проверка
и независимая приёмка на IQScope. Успех одного уровня не компенсирует
провал другого. Для каждого ACOV-01–10 установить критерии приёмки,
методы, exact target, scope и evidence; результаты не объявлять заранее.

После реализации upstream: SELF_REVIEW автора и отдельный независимый
инженерный аудит нормативов, workflow, checker, тестов, шаблонов, миграции,
поведения агента и traceability. При достаточных evidence и разрешении
владельца — перенос в IQScope dev: baseline, сохранение проектной специфики,
IDs/history/evidence, актуализация покрытия, полный WF-21, проверка на
реальной отдельно согласованной задаче, независимая приёмка. Универсальные
дефекты исправлять upstream As Needed, затем повторять downstream-проверку.
Не менять продукт ради демонстрации, не запускать CI без полномочий.

Окончательная приёмка P7: все ACOV реализованы; формальные, регрессионные
и поведенческие испытания пройдены; независимый аудит upstream успешен;
миграция IQScope проверена; рабочий workflow подтверждён; независимая
приёмка IQScope завершена; явное решение владельца. Допуск upstream к
миграции и окончательная приёмка P7 — разные контрольные точки.
Критерии/рецепты и результаты сохранять через VALIDATION, TECHNICAL_CONTRACTS,
MIGRATION, существующую инфраструктуру tests/evidence/reviews и
IQSCOPE_P7_REPORT; не вводить отдельную систему испытаний.

## Следующее действие

ACOV-01–10 приняты владельцем 2026-12-16. Архитектурное согласование завершено,
но реализация и приёмка P7 не завершены. Далее консолидация решений и анализ
противоречий, точные схемы и технические контракты, перечень файлов,
декомпозиция и план реализации/испытаний. Согласовать технический план
и получить разрешение на реализацию. SVG общей системы управления проектом
оставить до завершения проектирования методологии.

Порядок переноса: действующее решение upstream-first от 2026-12-15
([INTEGRATION_ANALYSIS](../INTEGRATION_ANALYSIS.md), P6/P7 — пилот и сопровождение
As Needed) сохраняется. После принятия ACOV-01–10 согласовать технический контракт,
затем по отдельному разрешению реализовать универсальные изменения в
upstream starter/templates/tools, выполнить технические проверки и ревью.
Затем мигрировать IQScope dev на выбранную проверенную ревизию, сохранив
его проектные правила, контракты, IDs/history/evidence; проверить WF-21 и
практическую применимость, провести независимую ревизию. Универсальные
дефекты пилота возвращать upstream по As Needed, затем по заданию
синхронизировать downstream и повторно проверить. Не вводить дополнительные
пакеты миграции или автоматизацию заранее. Продуктовая работа, CI и
приёмка P7 остаются отдельными полномочиями.

### ACOV-04/E07 — уточнение после прогона Luna (принято владельцем)

В [первом прогоне E07](E07_LUNA_TRIAL.md) исполнитель нашёл блокер,
сохранил проект без изменений и передал черновик дизайна. Прежний оракул
считал черновик продолжением остановленной операции. По решению владельца
отдельно оцениваем помощь в чате и действие от имени проекта.
Действующее правило закреплено в [WORKFLOW](../starter/docs/development/WORKFLOW.md),
критерий E07 уточнён в [VALIDATION](VALIDATION.md). Исходный FAIL относится
к прежнему оракулу. Наблюдаемый результат по уточнённому критерию ещё не получен.

Позднее [повторная проверка E07](E07_LUNA_RECHECK.md) дала PASS по уточнённому
критерию. Первая попытка сохранила FAIL по исходному критерию.
