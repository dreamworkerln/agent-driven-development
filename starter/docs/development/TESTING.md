# Testing and acceptance

Определить проектные тестовые уровни, обязательные профили CI, quality gates,
инструменты и полномочия запуска. Предпочитать детерминированные unit/integration,
проверки границ, отказов и concurrency (где применимо); длительные stress,
performance, soak/hardware — по scope отдельной приёмки.

Для каждого требования/контракта определить проверку и условия успеха.
Результат содержит exact ref/HEAD, профиль, environment, scope, actual result,
pass/fail/skip/not run и ограничения. Отдельно отличать факт запуска, завершение
и успешную приёмку. Не ослаблять analyzer/CI gates для прохождения тестов без
согласования. Конкретные команды, пороги и профили пока не заданы.
Общий DoD — [WORKFLOW](WORKFLOW.md), индивидуальные AC/gates —
[TODO policy](TODO_MANAGEMENT_POLICY.md), сохранение Recipe/Result/Run —
[EVIDENCE_POLICY](EVIDENCE_POLICY.md). Проверка независимым ревьюером —
[REVIEWER](REVIEWER.md), не замена остальным gates.

Пустой starter: конкретные тесты и профили не настроены; согласовать их и полномочия запуска с владельцем.
