# PROGRESS — Agent-driven development

## Текущее состояние (2026-12-14)

- Самостоятельный репозиторий: `dreamworkerln/agent-driven-development`, ветка `master`.
- Импортирован весь каталог `agent-driven-development/` из `dreamworkerln/iqscope` на `2f7a797d21a5edbb207d7bce93dae177fb9cacfa`.
- Импорт: `e7d052009374bc4f1b523efa1986e9de758e0089`. Все 44 исходных файла совпали по Git blob SHA и mode; исходный LICENSE целевого репозитория сохранён. История исходного проекта остаётся в IQScope; не переносилась целиком.
- D1–D10: starter 0.1 реализован; локальная проверка starter — 26 Markdown документов, 0 ошибок/предупреждений; checker unittest 7/7 PASS на исходном снимке. Инструменты starter не менялись при выделении репозитория.
- D11–D27: согласования №1–9 [модели TODO](TASK_MANAGEMENT_DESIGN.md) приняты и сохранены. Концептуальное согласование завершено 2026-12-13; точные технические детали уточнить при реализации. tasks.py не реализован.
- 2026-12-13 владелец принял включение Review & Audit Management как третьей самостоятельной подсистемы наряду с Architecture Management и TODO Management. R1–R10 / D28–D37 приняты 2026-12-13; функциональный контракт Review Management согласован. Уточнение R10.1 принято: tools/docs.py, tools/tasks.py, tools/reviews.py, единая подкоманда check. Концептуальное согласование D1–D37 завершено. Реализация новых инструментов и переименование существующего checker не начаты. Каноническая запись дальнейших согласований: [REVIEW_MANAGEMENT_DESIGN.md](REVIEW_MANAGEMENT_DESIGN.md).
- Интеграционный анализ D1–D37 выполнен 2026-12-13 на снимке 5fa39c26bac1828bb94280728fb8af48e22e928d: [INTEGRATION_ANALYSIS.md](INTEGRATION_ANALYSIS.md). Девять стыков A01–A09 разрешимы принятыми решениями; I1–I2 приняты 2026-12-13, I3–I6 приняты 2026-12-14; сохранены в TODO/Review design и INTEGRATION_ANALYSIS. Интеграционные согласования завершены; логическая структура starter утверждена. I6.1 принято 2026-12-14: отдельный каталог для каждой записи TODO/REVIEW с TODO.md/REVIEW.md; прежний плоский формат заменён. План P0–P8 сохранён; код и тесты не изменены/не запускались.
- P0: [TECHNICAL_CONTRACTS.md](TECHNICAL_CONTRACTS.md) сохранён 2026-12-14 на основе согласованного снимка 6f4bafcbd63f7dd88953f4e74e4ddfbeffc49fe4. Зафиксированы технические schemas, discovery, CLI, evidence locators/manifest, diagnostics, safe writes, inventory и тестовые сценарии. Код ещё не реализован; технические детали не выдаются за проверенные результаты.
- P1 (частично): актуализированы [MIGRATION.md](MIGRATION.md) и [карта миграции](templates/MIGRATION_MAP.md) для I6.1, переноса TODO/REVIEW/evidence, проверки покрытия и сохранения ID/истории. Процедура документирована, не проверена на новой реализации; P1 остаётся открытым.
- I6.2 (experiments) принято 2026-12-14: [EVIDENCE_POLICY](starter/docs/development/EVIDENCE_POLICY.md) создан; Recipe и компактный значимый Result в Git, полный Run во внешнем journal_of_experiments. Design/technical contracts/migration/template актуализированы. I6.2 (Review Exchange) принято 2026-12-14: канонические REVIEW в Git, полные оригинальные пакеты во внешнем journal_of_reviews, импорт уполномоченным агентом, без автоматической приёмки. Все интеграционные согласования завершены; P1 остаётся открытым.
- Практическое внедрение в IQScope и Chatter не проводилось. Исходная копия в IQScope остаётся историческим резервом, не местом дальнейшей разработки.

## Следующее действие

P1: доработать starter policies/templates/navigation, MIGRATION/VALIDATION по [TECHNICAL_CONTRACTS.md](TECHNICAL_CONTRACTS.md) и принятым design documents; далее P2–P6 реализация и фактические проверки. TODO и Review Management функционально согласованы. Фиксировать каждое принятое решение в этом репозитории. После анализа доработать starter и инструменты, проверить их. Пока не вводить обязательный bootstrap, не менять код/CI пилотных проектов. Работать через GitHub-коннектор по заданию владельца. CI нового репозитория не запускался.

Маршрут: [AGENTS](AGENTS.md) · [README](README.md) · [ROADMAP](ROADMAP.md) · [TASK_MANAGEMENT_DESIGN](TASK_MANAGEMENT_DESIGN.md) · [REVIEW_MANAGEMENT_DESIGN](REVIEW_MANAGEMENT_DESIGN.md).
