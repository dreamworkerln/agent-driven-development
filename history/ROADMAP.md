# ROADMAP — Agent-driven development

- [x] Согласовать D1–D10 и создать starter 0.1 (pilot).
- [x] Исследовать TODO-системы и сохранить проект D11–D27.
- [x] Выделить методологию в самостоятельный репозиторий.
- [x] Принять включение Review & Audit Management как третьей самостоятельной подсистемы (2026-12-13).
- [x] Завершить концептуальное согласование [D11–D27](TASK_MANAGEMENT_DESIGN.md) (№1–9 приняты 2026-12-13).
- [x] Согласовать функциональный контракт [Review & Audit Management](REVIEW_MANAGEMENT_DESIGN.md) (R1–R10, D28–D37, приняты 2026-12-13).
- [x] Согласовать единообразные имена CLI (R10.1): docs.py, tasks.py, reviews.py.
- [x] Провести [интеграционный анализ D1–D37](INTEGRATION_ANALYSIS.md), согласованности, структуры starter и плана реализации (2026-12-13).
- [x] Согласовать стыки I1–I6 из [INTEGRATION_ANALYSIS](INTEGRATION_ANALYSIS.md) (завершено 2026-12-14).
- [x] Согласовать I6.1: один каталог на каждый TODO и REVIEW (2026-12-14).
- [x] Закрепить [технические schema/CLI/evidence contracts](TECHNICAL_CONTRACTS.md) перед реализацией (P0, 2026-12-14).
- [x] Согласовать I6.2: Experiment Recipe/Result/Run и Review Exchange (2026-12-14).
- [x] P1: интегрировать starter policies, role routing, templates, migration/validation (2026-12-14); полная проверка впереди.
- [x] P2: docs.py check и shared helpers, 7 legacy + 23 новых тестов PASS (2026-12-15).
- [x] P3: tasks.py, TODO schema/dependencies/scheduling/inventory, 42/42 тестов PASS (2026-12-15); полное evidence tooling — P5.
- [x] P4: reviews.py, review schema/history/triage/inventory и общие межсистемные проверки; 54/54 тестов PASS (2026-12-15).
- [x] P5: evidence locator/manifest schema, availability/hash и интеграция двух CLI; 68/68 тестов PASS (2026-12-15).
- [x] P5.1: Operational Documentation — TOOLING, PLAYBOOK, AGENTS routing (принято владельцем 2026-12-15).
- [x] Уточнить границы P6/P7 и сопровождение As Needed: upstream-first, раздельные контексты, без нового регламента и отдельного натурного мини-проекта (принято 2026-12-15, см. INTEGRATION_ANALYSIS).
- [x] P6 (принято владельцем 2026-12-15 по ИАР6): регрессии, integration/negative tests на малых fixtures, чистый starter, независимый ИАР, устранение блокирующих дефектов; техническая готовность к пилоту.
- [ ] P7: ACOV-01–10, технический контракт, реализация P7.1–P7.5 upstream, технические/поведенческие испытания и независимый ИАР P7.6; после технической приёмки — P7.7, перенос на согласованную ветку IQScope dev, независимая ревизия, натурные workflows и решение владельца. Текущий статус в PROGRESS; наличие реализации не означает прохождение gate.
- [ ] После получения пригодной версии провести bootstrap разработки самой методологии.
- [ ] По отдельному заданию адаптировать LoRa Chatter, сохранив существующие TODO-ID и evidence.

До получения пригодного шаблона — обычное редактирование файлов, без обязательного
введения собственной системы TODO/ADR. Текущее состояние: [PROGRESS.md](PROGRESS.md).
