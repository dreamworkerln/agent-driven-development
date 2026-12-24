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
