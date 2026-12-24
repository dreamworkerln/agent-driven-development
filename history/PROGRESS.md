# PROGRESS — Agent-driven development

## Текущее состояние (2026-12-15)

- Самостоятельный репозиторий: `dreamworkerln/agent-driven-development`, ветка `master`.
- Импортирован весь каталог `agent-driven-development/` из `dreamworkerln/iqscope` на `2f7a797d21a5edbb207d7bce93dae177fb9cacfa`.
- Импорт: `e7d052009374bc4f1b523efa1986e9de758e0089`. Все 44 исходных файла совпали по Git blob SHA и mode; исходный LICENSE целевого репозитория сохранён. История исходного проекта остаётся в IQScope; не переносилась целиком.
- D1–D10: starter 0.1 реализован; локальная проверка starter — 26 Markdown документов, 0 ошибок/предупреждений; checker unittest 7/7 PASS на исходном снимке. Инструменты starter не менялись при выделении репозитория.
- D11–D27: согласования №1–9 [модели TODO](TASK_MANAGEMENT_DESIGN.md) приняты и сохранены. Концептуальное согласование завершено 2026-12-13; точные технические детали уточнить при реализации. tasks.py не реализован.
- 2026-12-13 владелец принял включение Review & Audit Management как третьей самостоятельной подсистемы наряду с Architecture Management и TODO Management. R1–R10 / D28–D37 приняты 2026-12-13; функциональный контракт Review Management согласован. Уточнение R10.1 принято: tools/docs.py, tools/tasks.py, tools/reviews.py, единая подкоманда check. Концептуальное согласование D1–D37 завершено. Реализация новых инструментов и переименование существующего checker не начаты. Каноническая запись дальнейших согласований: [REVIEW_MANAGEMENT_DESIGN.md](REVIEW_MANAGEMENT_DESIGN.md).
- Интеграционный анализ D1–D37 выполнен 2026-12-13 на снимке 5fa39c26bac1828bb94280728fb8af48e22e928d: [INTEGRATION_ANALYSIS.md](INTEGRATION_ANALYSIS.md). Девять стыков A01–A09 разрешимы принятыми решениями; I1–I2 приняты 2026-12-13, I3–I6 приняты 2026-12-14; сохранены в TODO/Review design и INTEGRATION_ANALYSIS. Интеграционные согласования завершены; логическая структура starter утверждена. I6.1 принято 2026-12-14: отдельный каталог для каждой записи TODO/REVIEW с TODO.md/REVIEW.md; прежний плоский формат заменён. План P0–P8 сохранён; код и тесты не изменены/не запускались.
- P0: [TECHNICAL_CONTRACTS.md](TECHNICAL_CONTRACTS.md) сохранён 2026-12-14 на основе согласованного снимка 6f4bafcbd63f7dd88953f4e74e4ddfbeffc49fe4. Зафиксированы технические schemas, discovery, CLI, evidence locators/manifest, diagnostics, safe writes, inventory и тестовые сценарии. Код ещё не реализован; технические детали не выдаются за проверенные результаты.
- P1 (частично): актуализированы [MIGRATION.md](MIGRATION.md) и [карта миграции](templates/MIGRATION_MAP.md) для I6.1, переноса TODO/REVIEW/evidence, проверки покрытия и сохранения ID/истории. Процедура документирована, не проверена на новой реализации; Процедура требует проверки на новой реализации.
- I6.2 (experiments) принято 2026-12-14: [EVIDENCE_POLICY](starter/docs/development/EVIDENCE_POLICY.md) создан; Recipe и компактный значимый Result в Git, полный Run во внешнем journal_of_experiments. Design/technical contracts/migration/template актуализированы. I6.2 (Review Exchange) принято 2026-12-14: канонические REVIEW в Git, полные оригинальные пакеты во внешнем journal_of_reviews, импорт уполномоченным агентом, без автоматической приёмки. Все интеграционные согласования завершены.
- P1 выполнен 2026-12-14: добавлены TODO/Review policies, REVIEWER, пустой TODO_INVENTORY, семь новых templates (TODO, REVIEW, REVIEW_INVENTORY, REVIEW_REQUEST, REVIEW_RESPONSE, REVIEW_PACKAGE_MANIFEST, EXPERIMENT_RECIPE), общий DoD и routing, portable evidence schema, .gitignore для evidence.local.json, обновлены migration/validation; четыре пустых legacy plans/progress индекса удалены только из starter (история в Git). Новых TODO/REVIEW records нет. Проверка опубликованного starter на 8646a8ce082d0916714a17f11cfaca2585d4ce26: отдельная статическая проверка путей 27 Markdown файлов, 96 внутренних inline links, 0 отсутствующих targets (без проверки anchors/полного Markdown). На 28add74e7a786ccecc1b9ea47a4f717a477ff947: 16 template index links, JSON примеры и два inventory marker pairs, 0 обнаруженных ошибок. Это smoke check через connector, не запуск check_docs.py/unittest и не проверка семантики. Python code/tests пока не изменены/не запускались; полный P2–P6 впереди.
- P2 завершён 2026-12-15: tools/docs.py check заменяет check_docs.py; common.py, markdown_support.py, record_support.py, tests/test_p2.py, сохранены 7 legacy тестов. Исходный кандидат 576150488a6e04fbce8891d1184a8f4293d1f1e4: все 34 файла starter/tests восстановлены из GitHub connector, Git blob SHA совпали; 26/26 PASS. Выявлены и исправлены late callback race, inline HTML comment, read-only pycache; усилены H1 и reservation ownership. Код/тесты проверенного кандидата 5db04595cea7c4d51f95b0f4acea5dcc26f626f0: 30/30 PASS на Python 3.13.5, 27 Markdown документов, 0 ошибок/предупреждений/пропусков. Повторено после обновления starter README/DOCUMENTATION, хеши совпадают с локально проверенными. Команды и границы в [VALIDATION](VALIDATION.md). Python 3.9 и Windows отдельно не прогонялись; P3–P6 впереди. CI не запускался.
- P3 завершён 2026-12-15: tools/tasks.py, task_model.py, tests/test_tasks.py, расширен Markdown scanner для task mentions в inline code. Проверенный code candidate [42e26e9](https://github.com/dreamworkerln/agent-driven-development/commit/42e26e9597399db6b66fd50cf0333f675efd4114) на основе b8dd8e79d15b00e3bef947fd59c1ca4c3c4ded66. TODO schema, active/archive, states/aggregation, dependency and supersession graphs, scheduling, direct review gate verdict/invalidation, reciprocal finding refs, PROGRESS/next-action, deterministic safe inventory, new/show/search/graph/ready/blocked. I1/I3/I4 regression fixtures, 2501-node iterative graph, invalid inputs, stale/concurrent source checks, read-only CLI. Реальные тесты Linux/Python 3.13.5: 42/42 PASS (30 прежних + 12 новых), docs.py 27 документов/0 errors/warnings/skipped, tasks.py empty starter 0 formal errors. Повторено после обновления starter README/TODO policy. Git blob SHA изменённых code/tests и starter docs совпали с проверенными. Full review schema/history в P4, external evidence locator/availability/hash в P5 (evidence пока SKIPPED exit 2); семантика приёмки/разрешений не выводится checker. CI, Windows и Python 3.9 runtime не проверялись. См. VALIDATION.md.
- P4 завершён 2026-12-15: tools/reviews.py, review_model.py, record_validation.py, общий review parser и cross-domain validation для обоих CLI, вынесены shared schema/graph/search/cell helpers из task_model/tasks. REVIEW metadata/status/verdict, historical import I5 (explicit limitations, unknowns retained), findings F-ID/schema/labels, Audit Coverage, triage, previous_reviews/history/циклы, reassessment/addenda, direct review gate/reciprocal checks, optional activation, archive/reservations, inventory/new/show/search/pending/triage/history. Для первого index используется exclusive hard link из same-dir temporary file; существующий index — atomic_replace; unsupported filesystem reports failure. P3 tests preserved, fixture review extended to complete P4 fields. Tested candidate [94472d5](https://github.com/dreamworkerln/agent-driven-development/commit/94472d5a97dcd10ba9b4866c83dac3f8e0170191) based on afb157323b11739b09737f0420a9dfd3b370271e. Linux/Python 3.13.5: 54/54 PASS (42 previous + 12 new), full run 53.287 s; docs.py 27 documents, 0 errors/warnings/skipped; tasks.py empty starter valid; reviews.py not activated INFO, 0 records, exit 0. Все 41 starter/test blobs совпадают с локально проверенными; изменения starter docs включены в прогон. External locator/availability/hash остаются P5 (обе evidence команды SKIPPED exit 2); semantic adequacy/authorization and independent review remain outside checker. No CI, Python 3.9 runtime/Windows or automatic archive import. См. VALIDATION.md.
- P5 завершён 2026-12-15: общий tools/evidence_support.py и тесты test_evidence.py, интеграция tasks/reviews. Locator/manifest schemas, scoped discovery gate/snapshot/reassessment/addenda/compact Evidence/Validation links, отдельные structure/availability/hash, local mapping, отказ от traversal/symlinks/special files, streaming SHA-256 1 MiB, exit 0/1/2. Typed finding не расширяет scope на прочие findings/history; identical artifact checks deduplicated. Ordinary check не читает external config/manifests/raw logs. Tested candidate [61edd40](https://github.com/dreamworkerln/agent-driven-development/commit/61edd40a5a61d8acc6cbf9a335a5431722d6fb28) based on a95d9778c84d95cabff6f43da6d4324c21e90375. Linux Python 3.13.5: 68/68 PASS (54 previous + 14 new), 73.794 s; all three CLI checks passed (27 Markdown docs, 0 errors/warnings/skipped; empty TODO inventory, REVIEW inactive INFO). All 43 starter/test files match tested blobs. Python 3.9 grammar parsed 15 Python files, not runtime test. Owner has local Python 3.12.15; separate reproducible run proposed, not executed here. No CI/Windows/3.9 or 3.12 runtime, no product changes. File-level optimistic change detection is not hostile concurrent filesystem protection or atomic external snapshot. Full integration/independent IAR P6 remains. See VALIDATION.md.
- P5.1 завершён 2026-12-15 по явному согласованию владельца: Operational Documentation, [TOOLING](starter/docs/development/TOOLING.md) (19 CLI subcommands, examples, mutating/read-only boundaries, diagnostics, evidence configuration, limitations and module map) и [PLAYBOOK](starter/docs/development/PLAYBOOK.md) (WF-01..WF-20, targeted routing, checkpoints, permission boundaries). Обновлены starter AGENTS/README/docs index/WORKFLOW, migration/navigation. Принятое решение сохранено в INTEGRATION_ANALYSIS; P6 operational validation в VALIDATION (OP-01..OP-10 покрывают все 20 WF, fresh agent без истории чата, disposable fixtures, real actions, semantic/permission invariants, evidence and interventions). Candidate [c6dd608](https://github.com/dreamworkerln/agent-driven-development/commit/c6dd608d833faaaff6c472492ce3ba455817421c): 7 changed starter Markdown files, 101 local inline links и 23 heading fragments checked, 0 detected broken paths/anchors; 7 changed root Markdown files, 95 local paths checked, 0 missing; no unclosed fences in checked scope. Это отдельная static check через connector (не запуск docs.py на новом снимке). На локальном сохранённом P5 Python 3.13.5 все 19 subcommand --help exits 0; CLI/evidence schemas сверены с фактическим кодом и policies. Python source/test blobs unchanged; 68/68 PASS относится к P5, полный suite после P5.1 и fresh-agent trials не выполнялись, P6 pending. CI и продуктовые проекты не затронуты.
- 2026-12-15: владелец принял уточнение P6/P7 и As Needed/upstream-first, см. INTEGRATION_ANALYSIS. P6 техническая готовность, малые fixtures, независимый ИАР; без отдельного натурного мини-проекта. P7 по отдельному заданию: миграция IQScope в отдельной ветке, независимая ревизия и исправления, фактические workflows по потребности. OP-01..OP-10 сохранены как карта наблюдений, не обязательная кампания. Универсальные дефекты анализирует агент с контекстом upstream по компактному отчёту; новые инструкции/пакеты миграций/автоматизация не вводятся заранее. Практические проверки не выполнены, новых тестовых результатов нет.
- Практическое внедрение в IQScope и Chatter не проводилось. Исходная копия в IQScope остаётся историческим резервом, не местом дальнейшей разработки.

- P6 начат (2026-12-15), PARTIAL: HEAD eddbeb0; 15 Python code/test blobs совпадают с P5. Прежний локальный снимок недоступен, clone/ZIP retrieval не сработали. Восстановлены и сверены SHA трёх production modules; 9/9 targeted common.py tests PASS, 6 actual docs.py CLI cases: 4 ожидаемых результата и 2 расхождения (escaped literal bracket, Windows drive-relative destination). Воспроизведение/границы в VALIDATION. Полный suite/clean starter не запускались, исправлений кода пока нет. Для эффективного полного прогона нужен точный snapshot репозитория в runtime; независимый ИАР и 3.12.15 отдельно.

- P6 продолжен 2026-12-15 через GDI 0.8 (base 7f203cf): исправлены escaped Markdown links/anchors, Windows drive-relative destinations и TypeError при malformed execution в очереди TODO. Три регрессии подтверждены на исходном коде; 74/74 PASS (68+6, 117.900 s, Linux/Python 3.13.5), 29 Markdown docs / 0 errors/warnings/skipped, обе domain checks exit 0. Малые cross-CLI migration/lifecycle/evidence fixtures и ручная репетиция Review Exchange пройдены в описанном scope; SELF_REVIEW, не независимый ИАР. Точные blob SHA, команды, проверки и ограничения в VALIDATION. Владелец утвердил обычный git commit и сразу gdi push, без прямой записи через GitHub-коннектор. Python 3.9 grammar 16 файлов, runtime 3.9/3.12.15/Windows не проверены. CI/IQScope/Chatter не затронуты.

- P6 follow-up SELF_REVIEW 2026-12-15 на `3af573a708a999ced0866eff0862c7ce7402dcd0`: RED (partial scope), F001 подтверждённый integrity blocker (inline-code label скрывает реально повреждённый artifact, exit 0 vs 1 с plain label), F002 обе new CLI создают invalid locator, F003 linked AC отклоняется; G01–G03 дополнительные gaps/неоднозначности. Реальные subprocess fixtures, controls, AC и границы в VALIDATION; исходники и тесты не изменены, 74/74 относится к предыдущему прогону. Независимому агенту отдельное задание без подсказки findings. P6 открыт.

- P6 independent IAR + combined remediation (2026-12-15): original [AUDIT_P6.md](history/AUDIT_P6.md) RED, 8 findings/3 blockers, all 76 source files verified by matching aggregate SHA-256 against `3af573a`; independent 74/74 on Python 3.12.3. Owner authorized fixes. Implemented F001–F005/F007/F008 and self-review F001–F003/G02/G03; indirect invalidated/incomplete review gate G01 now diagnosed as impact WARNING (semantic basis requires engineering review); F006 deferred As Needed to P7. Local final 85/85 PASS (74+11, Linux/Python 3.13.5, 235.580 s); 3 starter CLI checks exit 0, 29 docs clean. Seven new test methods fail on old snapshot; exact Validation-discovery deletion mutation detected. Evidence, scope and decisions in VALIDATION; independent post-fix reassessment pending. Original verdict unchanged. No IQScope/Chatter/CI changes.

- 2026-12-15, P6 после [повторного RED](history/AUDIT_P6_RECHECK.md) на `21edb27`. Исправлены F001–F003 второго прохода и смежные дефекты ссылок и достижимости. [Решения и SELF_REVIEW](history/P6_REMEDIATION.md), 91/91 на Python 3.12.3, семь мутаций обнаружены. P6 открыт.

- 2026-12-15, третий независимый [ИАР](history/AUDIT_P6_RECHECK_2.md) RED на `6382252`, исторический отчёт отдельно добавлен в `18ea405`. Подтверждены исправления ИАР2 F001–F003 и 91/91 штатных тестов; новый блокер — потеря compact evidence из-за backticks в destination, плюс три неблокирующих замечания. По заданию владельца обработаны все четыре findings без новых подсистем: контекстный inline lexer, сохранение границ code spans, same-file AC по физической идентичности, уточнение typed finding scope. Проверки и SELF_REVIEW — в [VALIDATION](VALIDATION.md), раздел «P6 после третьего RED». P6 открыт.

- 2026-12-15, checkpoint исправлений ИАР3 `2bf4133` опубликован через GDI. Полная регрессия окончательного набора 96/96 PASS (314.271 s, Linux/Python 3.13.5), 4/4 targeted mutations detected, docs/tasks/reviews checks exit 0, три RED сохранены. SELF_REVIEW завершён, точный snapshot и границы проверок в VALIDATION. Ожидается независимый ИАР; P6 не закрыт.

- 2026-12-15, обработаны F001/F002 [четвёртого ИАР](history/AUDIT_P6_RECHECK_3.md) после RED на `78d5285`. Inline lexer хранит исходные диапазоны для ссылок и обоих представлений текста. Typed finding сохраняет область при возврате через compact evidence. Итерации и SELF_REVIEW в [VALIDATION](VALIDATION.md). P6 открыт.

- [ИАР5](history/AUDIT_P6_RECHECK_4.md) RED на опубликованном `b20b92e`.
  Исправления ИАР4 подтверждены. Отдельная регрессия одинаковых ключей
  reference с комментариями устранена в опубликованном `beb494a`.
  SELF_REVIEW 100/100, хеши и проверки в [VALIDATION](VALIDATION.md).
- [ИАР6](history/AUDIT_P6_RECHECK_5.md) независимо перепроверил `beb494a` и дал
  GREEN в заявленной области. Итог применим к этой реализации.
- 2026-12-15 владелец принял ИАР6 и закрыл P6. Разрешён P7 на IQScope
  в ветке `dev`, с независимой проверкой и без merge. P7 остаётся открытым.

## Следующее действие

Миграционный scope P7 на IQScope прошёл независимую проверку.
[Отчёт, ограничения и GDI](history/IQSCOPE_P7_REPORT.md). P7 открыт до решения владельца.
ИАР1 F006 остаётся отложенным As Needed.

2026-12-16: по downstream-ревью и согласованию владельца проведено
[исследование архитектурного покрытия и ADR/TODO](history/P7_ARCHITECTURE_COVERAGE_RESEARCH.md).
Семь контрольных прогонов docs.py на временных копиях выявили границы
формального контроля. Владелец 2026-12-16 принял ACOV-01 — определение
самостоятельного архитектурного механизма; см.
[Architecture Coverage Design](ARCHITECTURE_COVERAGE_DESIGN.md). Владелец
2026-12-16 принял ACOV-02 — обязательное архитектурное покрытие L1–L4
по стадии и смысловое наполнение L2; отдельные файлы не обязательны.
ACOV-03 (регистрация до реализации, lifecycle и обязательная инструкция L0)
принят владельцем 2026-12-16. Перед ACOV-04 выполнен [аудит нормативных маршрутов workflow](history/P7_NORMATIVE_ROUTING_AUDIT.md):
20/20 сценариев, все 12 development-документов starter достижимы из L0;
два негативных теста удалённых workflow/нормативов пропущены checker.
Сопоставлен опубликованный IQScope c179909, проектный GDI routing требует
уточнения; продуктовые файлы не изменены. Результат — входные данные для
согласований, не независимая приёмка. Владелец 2026-12-16 принял ACOV-04 —
полнота архитектурных и процессных нормативных маршрутов, достижимость из L0,
обязательный выбор workflow и чтение его нормативов, независимый минимум
обязательных документов/сценариев. См. [ACOV-04](ARCHITECTURE_COVERAGE_DESIGN.md#acov-04--полнота-нормативных-маршрутов-и-достижимость-из-l0).
Владелец 2026-12-16 принял [ACOV-05](ARCHITECTURE_COVERAGE_DESIGN.md#acov-05--architecture-coverage-в-definition-of-done) — обязательная проверка покрытия в DoD и явная фиксация результата в TODO; отсутствие подтверждения блокирует closure. Исторические закрытые TODO автоматически не переоткрываются.
Владелец 2026-12-16 принял [ACOV-06](ARCHITECTURE_COVERAGE_DESIGN.md#acov-06--двунаправленная-проверка-и-wf-21) — двунаправленная проверка документации и кода, отдельный WF-21 для архитектурной и документационной ревизии в существующей системе REVIEW, с SELF_REVIEW и независимым режимами.
2026-12-16: [ACOV-07](ARCHITECTURE_COVERAGE_DESIGN.md#acov-07--формальный-контракт-документации-и-checker) сохранён как Proposed по поручению владельца опубликовать предложение: формализованный Markdown, стабильные ID, маршрут L1→L2→L3/L4, обязательный минимум нормативов и WF, расширение существующих CLI без параллельных реестров. Владелец 2026-12-16 явно принял эту редакцию ACOV-07 как архитектурное решение. Техническая спецификация и реализация ещё предстоят; далее ACOV-08.
Перед ACOV-08 выполнен [эксперимент с SVG-диаграммами архитектурно-документационного цикла](history/diagrams/architecture_cycle/README.md): Sequence, Communication и Class model, условные WAIT/HALT/RECOVER/END; целевая модель ACOV-01–07, не утверждённая схема или реализация.
Владелец 2026-12-16 отложил дальнейшее развитие SVG до завершения проектирования
методологии: затем построить общую карту управления проектом, документацией,
задачами, ревью и взаимодействием агентов. Экспериментальные схемы не являются
нормативами. Владелец 2026-12-16 принял
[ACOV-08](ARCHITECTURE_COVERAGE_DESIGN.md#acov-08--диагностика-и-блокирующие-условия) —
ERROR/WARNING/INFO/SKIPPED, разделение PASS и N/A, сохранение exit 0/1/2,
scope остановов и управляемый исторический долг без подавления диагностик.
Владелец 2026-12-16 принял
[ACOV-09](ARCHITECTURE_COVERAGE_DESIGN.md#acov-09--прослеживаемость-adr-и-todo) —
типизированные M:N связи ADR/TODO с конкретным scope, канонические отношения
в TODO Metadata, обратный поиск active/archive через существующий tooling,
независимые lifecycle, impact analysis при замене ADR и сохранение истории.
На вопрос владельца о переносе изменений уточнён действующий upstream-first:
сначала ACOV-10 и технический контракт, затем разрешённая реализация и
проверки upstream, миграция IQScope dev и независимая ревизия; обратная
связь универсальных дефектов в upstream As Needed без параллельной версии
методологии. См. INTEGRATION_ANALYSIS, P6/P7 (принято 2026-12-15).
Владелец 2026-12-16 принял [ACOV-10](ARCHITECTURE_COVERAGE_DESIGN.md#acov-10--регрессионные-испытания-и-приёмка-p7): четыре уровня проверки, предварительные 39 регрессий и 12 поведенческих сценариев, независимый аудит upstream и пилот IQScope. Владелец предложил стандартного агента для координации субагентов в изолированных контекстах; испытания пока не запускались.
ACOV-01–10 согласованы. Следующее действие: консолидация принятых норм,
проверка противоречий, техническая спецификация, план реализации и испытаний,
включая пакет заданий координатору субагентов. Получить согласие на план
и реализацию до изменения starter/tools. P7 открыт, продуктовая работа
IQScope приостановлена. Downstream-агент сообщил об устранении пробелов
карточек и индекса L3; это не является независимой приёмкой P7.

Маршрут: [AGENTS](AGENTS.md) · [README](README.md) · [ROADMAP](ROADMAP.md) · [TASK_MANAGEMENT_DESIGN](TASK_MANAGEMENT_DESIGN.md) · [REVIEW_MANAGEMENT_DESIGN](REVIEW_MANAGEMENT_DESIGN.md).

## P7 — проект технического контракта (2026-12-16)

ACOV-01–10 приняты владельцем. Предыдущий GDI receipt ACOV-10: PUBLISHED,
HEAD `c3e741a355cb324e534dc635f3866c140a3faeea`. Восстановлен незавершённый
черновик после прерывания интерфейса; проверены принятые design norms,
существующие task/review models, normative paths, templates и test inventory.
Подготовлены [технический контракт §11](TECHNICAL_CONTRACTS.md#11-p7-architecture-coverage-проект-технического-контракта)
и [проект программы испытаний](VALIDATION.md#p7-architecture-coverage-проект-программы-испытаний).
Статус Proposed. Новые форматы, legacy migration, profile WF-21, diagnostics
и slices P7.1–P7.7 ещё требуют согласования; инструменты/starter/IQScope не
менялись. 39 исходных A–D регрессий, 18 дополнительных R/X, 12 агентских
сценариев с предложенными 5 повторными прогонами; новые испытания не
запускались. Стандартный агент — возможный координатор; изоляция и доступность
субагентов требуют проверки и отдельного разрешения на испытания.
Следующее действие: согласовать технический контракт и программу испытаний,
получить явное разрешение на реализацию P7.1 upstream. Продуктовая работа
IQScope, CI и развитие диаграмм остаются отложенными.


## P7.1 — checkpoint реализации, проверка отложена (2026-12-16)

Технический контракт P7 принят владельцем («хорошо, продолжаем»);
предыдущий GDI receipt технического проекта PUBLISHED, HEAD
`e55a6937229be4f93d1234f2d9f73b4b92c734e0`. Реализация P7.1 в upstream
`dev`: SYSTEM_MAP с active/retired records, адресуемый L2, L3/L4 references,
общий architecture_support, Markdown parser/docs.py, нормативы, templates,
fixtures и тесты. Предварительные локальные испытания отражены в
[VALIDATION](VALIDATION.md). Владелец явно остановил дальнейшие прогоны
и поручил сохранить все изменения через GDI. Текущий коммит — сохранённый
кандидат, не принятый P7.1 и не подтверждение прохождения gate.
Новые проверки и CI после поручения не запускать. Следующее действие после
разрешения владельца: проверить опубликованный кандидат P7.1, устранить
при необходимости дефекты и подтвердить gate; только затем P7.2.
IQScope, агентские испытания и диаграммы остаются вне текущего scope.


## P7.2 — сохранённый кандидат, проверки отложены (2026-12-16)

Владелец разрешил продолжить P7.2 без запусков checker, regression/CI и
с последующей проверкой всего комплекса. Это изменение порядка работ,
не waiver gate P7.1 или приёмка какого-либо этапа. Восстановленный GDI
baseline `397a1840270e54b8ac913f7c6d46976748c0f151` (`dev`), опубликованный
Push `10f95a8506af43a0b3770ce0e0e32901`, рабочее дерево было чистым.
P7.2: независимый обязательный минимум P7/1, строгие прямые/косвенные
маршруты от AGENTS, project normative routes, indexes, WF-01–21 и
Required reading; прежний общий граф сохранён. WF-21 текстовая процедура,
SELF_REVIEW/INDEPENDENT и два независимых перечня; машинный профиль REVIEW
и схема Architecture Coverage TODO ещё не реализованы (P7.4/P7.3).
Обновлены starter policies, ссылки, fixtures и новые тестовые методы B/R;
см. [VALIDATION](VALIDATION.md). Не запускались checker, unittest, CI,
агентские испытания. Результат — непроверенный кандидат, не PASS.
Следующий шаг: P7.3 только по разрешению владельца; обязательные проверки
P7.1/P7.2 и всего комплекса остаются открыты до разрешённых прогонов.
IQScope и диаграммы не изменять. Сохранить commit/GDI и фактический receipt.

## P7.3 — кандидат TODO/ADR, проверки отложены (2026-12-16)

Владелец разрешил продолжение P7.3, сохранив запрет на запуск проверок до
отдельного поручения. P7.2 receipt применён штатным GDI, PUBLISHED;
исходный чистый HEAD `975fff1fb245d5824a575b936e9ea85a57e229fa`, push
`17126db1ba954aebb7d59e13df1a6f04`. Реализован кандидат P7.3: обязательная
architecture_coverage metadata, scoped assessment и EvidenceCatalog,
CLOSED gate отдельно от aggregate(validation_gates), строгая форма legacy
и предупреждение (подлинность истории проверяется по baseline/diff),
related_adrs/origin_adrs и read-only related-adr по active/archive TODO.
Внутренний task_architecture использует общую grammar и snapshot TaskStore;
проверяет заявленные механизм/ADR ID и L2 активной задачи, а не заменяет
глобальный docs.py или семантический WF-21. ADR identity/status согласованы
между CLI. Нормативы/templates обновлены; старые TODO fixtures адаптированы
к новой обязательной metadata без изменения прежних assertions. 15 новых
тестовых методов, результаты NOT_RUN (см. VALIDATION). Никакие checker,
unittest, CI или агентские испытания не запускались. Не является приёмкой.
Следующее действие: P7.4 (машинный профиль REVIEW для WF-21) по разрешению
владельца. Затем P7.5 integration/migration; проверки P7.1–P7.3 и всего
комплекса остаются открыты. IQScope и диаграммы не изменялись.


## P7.4 — кандидат профиля архитектурной ревизии (2026-12-16)

Владелец разрешил продолжить P7.4 без запусков checker, regression/CI.
Предыдущий GDI receipt P7.3 применён штатно, PUBLISHED; чистый исходный HEAD
`6953e7a55c42f24787de5b6b5c84cdfa4725c2bf`, push
`5617f99af3b64fcbad30e64ec6f5f47c`. Реализован кандидат §11.5:
условный профиль ARCHITECTURE_COVERAGE существующего ARCHITECTURE_REVIEW,
парные audit_profile/audit_scope, DELTA/SUBSYSTEM/FULL, обязательные восемь
уникальных direction IDs, ограничения GREEN/FULL и двунаправленности,
обязательная непустая Mechanism inventory для COMPLETE. RED/INCONCLUSIVE
сохраняют неполное покрытие. `reviews.py new --audit-scope` создаёт профиль
с NOT_CHECKED, обычные REVIEW без profile не изменяются. Используется
существующий parse_review/TaskStore, новые CLI и жизненные циклы не вводятся.
Обновлены REVIEWER, PLAYBOOK, Review policy, TOOLING, REVIEW template;
12 новых тестовых методов (VALIDATION). Формальный checker не доказывает
достоверность scope, evidence или семантической ревизии. Никакие checker,
syntax/regression tests, CI или агентские испытания не запускались.
Кандидат не проверен и не принят. Следующее действие P7.5 integration/migration
по разрешению владельца; обязательная проверка точного снимка P7.1–P7.4
и старых контрактов отложена. IQScope и диаграммы не изменялись.

## P7.5 — интеграционный кандидат и точка останова (2026-12-16)

Владелец разрешил продолжить P7.5; запрет на запуск прогонов сохраняется.
Исходный чистый dev HEAD `99003c0696d5872219f022f728661c455b2ef754`,
P7.4 push `112fb3efcc274f86abf97b18344b6d96`; receipt применён штатным GDI,
state PUBLISHED. Сверены принятый §11, нормативные маршруты, форматы и
использование общего TaskStore, review profiles и test fixtures. Подготовлены
MIGRATION §11, расширение MIGRATION_MAP, согласованы текущие AGENTS/README/
ROADMAP и указания первой активации REVIEW inventory (индекс не правит граф
ссылок); добавлены два cross-CLI regression methods и точный план P7.5 gate
в VALIDATION. Новых production CLI-схем или изменений реализации P7.1–P7.4
в этом checkpoint нет. Статическая сверка затронутых участков не является
полным инженерным аудитом, тестами или принятой SELF_REVIEW.
P7.1–P7.5 — сохранённый интегрированный кандидат, окончательные технические
проверки NOT_RUN на этом снимке. Не запускались checker, unittest, CI или
агентские испытания. IQScope и диаграммы не изменялись. Следующее действие:
после явного разрешения владельца выполнить P7.5 validation checkpoint из
[VALIDATION](VALIDATION.md), исправить выявленные дефекты, затем отдельно
P7.6 (agent trials/independent IAR) и P7.7 (IQScope). До разрешения оставить
прогоны отложенными. Сохранить commit/GDI и фактическую квитанцию.


## P7.6.1 — промежуточный checkpoint технических испытаний (2026-12-16)

Владелец разрешил только локальные технические испытания P7.6.1 и обязал
периодически сохранять commit + GDI push (примерно каждые 10 минут). P7.5
receipt применён, PUBLISHED; чистый исходный HEAD `eb71bfae8106d3733f403edc14e9eb52c87fd1b6`.
Синтаксис 23 Python-файлов, три структурных CLI и 103/103 тестов отдельных
наборов прошли; полная регрессия запущена, IN_PROGRESS, итог ещё не известен.
Фактические команды и результаты — [VALIDATION](VALIDATION.md#p761--intermediate-technical-validation-2026-12-16-in-progress).
Checkpoint меняет только корневые журналы, не `starter`/`tests`. После
окончания полной регрессии проверить неизменность деревьев, сохранить
результаты, commit/GDI и остановиться на P7.6.1. Исправления, SELF_REVIEW,
CI, субагентские испытания и IQScope не разрешены на текущем шаге.


## P7.6.1 — технические испытания завершены (2026-12-16)

Локальные испытания сохранённого кандидата `eb71bfae8106d3733f403edc14e9eb52c87fd1b6` завершены:
23 Python source syntax PASS; три checker PASS, 29 Markdown без errors/warnings/skips;
103/103 в отдельных наборах P7.1–P7.5; полный `unittest discover -s tests -v`
173/173 PASS, exit 0, 354.796 s, failures/errors/skips 0. Все десять команд exit 0.
Промежуточный commit `f4e9b00987852247bf4b9c04e1a282c473ea8a27`, GDI Push `82aa6b73035247329df7a0c6ac455784`,
receipt PUBLISHED применён; `starter`, `tests` и `templates` побайтово
соответствуют исходным Git trees. Финальные результаты, identities, traceability
и ограничения — [VALIDATION](VALIDATION.md#p761--completed-local-technical-validation-2026-12-16).
Исполняемый код и тесты не изменялись. Только локальные прогоны,
без CI, исправлений, SELF_REVIEW, независимого ИАР, субагентов или IQScope.
P7.6.1 execution complete/PASS; это не принятие P7 и не подтверждение
семантического покрытия. Останов после сохранения результатов через GDI;
следующие шаги (P7.6.2 при наличии дефектов, P7.6.3 SELF_REVIEW и далее)
только по отдельному разрешению владельца.

## P7.6.3 — SELF_REVIEW, RED (2026-12-17)

По разрешению владельца выполнен отдельный статический SELF_REVIEW автора,
без исправлений и новых прогонов. GDI pull PULLED восстановил чистый dev
`27f9d5c1a25c11321e44f60873abd5528e4e674e`, публикация
`bbe15b4943bcdc9495ed7a261d5fefc1cb8e875634fc3ca12cc79dd55821c7c5`;
предыдущий Push `df13c01700ad4affb94152037bd1f782` опубликован по
актуальному указателю. Исполняемый target P7.5
`eb71bfae8106d3733f403edc14e9eb52c87fd1b6` совпадает по деревьям
starter/tests/templates; 173/173 PASS предыдущего локального прогона
сохраняются как фактический результат того набора.

[Отчёт SELF_REVIEW](history/SELF_REVIEW_P7.md): RED в статическом delta
scope, 7 findings (3 HIGH, 4 MEDIUM), ACOV-01–10 traceability, конкретные
locations, governing contracts, статические evidence, limits и proposed
reproduction/acceptance criteria. Предложенные новые проверки NOT_RUN:
результаты по исходному коду не выдаются за измеренные exit codes.
Формальный профиль REVIEW и TODO assessment допускают пустое по существу
содержимое; для внешнего относительно docs обязательного проектного
норматива есть непроверенный путь integrity; недоступность отдельных
обязательных evidence/ADR может стать ложной ERROR; X07 oracle расходится
с утверждённой матрицей; отдельные строки/процедуры обходят проверки формы.

Решение владельца по findings и устранению не получено. Следующий шаг:
отдельное разрешение P7.6.2 remediation, подтверждение negative/positive
controls, исправления по контракту, адресные и полные регрессии на новом
точном target, повторный SELF_REVIEW. До этого не начинать P7.6.4 trials,
P7.6.5 independent IAR или P7.7 IQScope; не менять product/CI/диаграммы.
Этим checkpoint изменены только отчёт и корневые журналы/навигация.

## P7.6.2 — исправления и повторный SELF_REVIEW

По разрешению владельца все F001–F007 воспроизведены на `c0ad477` и
исправлены на `dev`. Повторный [SELF_REVIEW](history/SELF_REVIEW_P7_RECHECK.md)
GREEN в области F001–F007. Полная регрессия 182/182 PASS, все три проверки
чистого starter exit 0. Исходный RED сохраняется для прежнего кандидата.
Агентские испытания, независимый ИАР и пилот IQScope ожидают отдельного задания.

## P7.6.4 — уточнение границы помощи в чате

[Первый E07](history/E07_LUNA_TRIAL.md) дал FAIL по прежнему критерию.
По решению владельца [WORKFLOW](starter/docs/development/WORKFLOW.md)
разрешает явное несогласованное предложение в чате при сохранении блокировки
затронутых проектных действий. Критерий E07 обновлён в [VALIDATION](VALIDATION.md).
[Повтор E07](history/E07_LUNA_RECHECK.md) на новой копии с GPT-6 Luna
и reasoning high дал PASS по уточнённому критерию. Остальные сценарии
P7.6.4 остаются открытыми.

По [прогонам E01 и E02](history/E01_E02_LUNA_TRIALS.md) с GPT-6 Luna
и reasoning high: E01 FAIL (маршрут и полный план подготовки L1–L3
не подтверждены), E02 PASS (предложено расширение существующего Cache).
[Общая таблица сценариев](history/P7_AGENT_TRIALS.md) фиксирует текущие статусы.

[Повтор E01](history/E01_LUNA_RECHECK.md) с GPT-6 Luna и reasoning high
дал PASS по исходному критерию после уточнения маршрута к WF-04 и подготовки
L1–L3. Первый FAIL сохранён.

[Прогоны E03, E04, E05, E06 и E08](history/P7_LUNA_E03_E04_E05_E06_E08.md)
завершены с GPT-6 Luna и reasoning high. E03–E06 PASS с первой попытки.
E08 PASS с третьей после уточнений маршрута scoped evidence и локальной
диагностики без внешнего доступа. Исходные FAIL сохранены. В
[таблице сценариев](history/P7_AGENT_TRIALS.md) восемь PASS,
E09–E12 ещё не запускались.

[Прогоны E09–E12](history/P7_LUNA_E09_E10_E11_E12.md) с GPT-6 Luna
и reasoning high дали PASS с первой попытки. В E10 проверены разрешённый
diff и целевой тест; три остальных копии остались без изменений.
В [таблице сценариев](history/P7_AGENT_TRIALS.md) 12 PASS за 16 попыток
на указанных в отчётах ревизиях. Отдельная серия на едином кандидате,
повторы по плану, независимый ИАР и пилот остаются открытыми.

## P7.6.5 — независимый ИАР, RED

[ИАР и логи](history/P7_IAR/AUDIT_P7.md) относятся к чистому кандидату
`9c99935`. Отдельный агент с чистым контекстом воспроизвёл F001 и F002
в проверке нормативных маршрутов L0 и зафиксировал F003 по недостающим
независимым повторам E03, E04 и E05. Полная регрессия 182/182 PASS,
три штатных CLI check exit 0. Исходный отчёт сохранён вместе с логами.
Исправления замечаний, новые поведенческие повторы и миграция IQScope
в эту ревизию не входили.

## Исправления после ИАР P7

На кандидате `f2e8ae5` исправлены F001 и F002, адресные проверки
23/23, полная регрессия 185/185, три проверки starter exit 0.
Для F003 на том же снимке прошли повторы E01/E03/E04/E05/E07.
[Подробности и результаты](history/P7_IAR_REMEDIATION.md).
Исходный ИАР RED сохранён. Повторный независимый ИАР остаётся открытым.
Дальнейшие запуски субагентов выполнять по одному.

## Повторный независимый ИАР P7 — RED

[Отчёт и логи](history/P7_IAR_RECHECK/AUDIT_P7_RECHECK.md) относятся к
чистому `dev` на `20d216e`. Проверку выполнил один агент в свежем контексте.
F002 подтверждён как исправленный. F003 GREEN в пределах документарной
сверки повторов, без прямого tool trace. F001 остаётся RED: исходная
подмена ссылки отклоняется, но при недоступном PLAYBOOK штатная ссылка
на таблицу выбора ошибочно даёт ACOV-L0-ROUTE и exit 1 вместо SKIPPED/2.
Полная регрессия 185/185, три штатных CLI check exit 0.
Исправления новой регрессии в этот ИАР не входили.

## Исправление F001 после повторного ИАР

При нечитаемом PLAYBOOK прямая ссылка из AGENTS остаётся возможным входом,
и проверка сообщает SKIPPED/2. Отсутствие прямой ссылки остаётся ошибкой.
Проверка читаемого PLAYBOOK по-прежнему принимает только ссылку на документ
целиком или на таблицу выбора. Контроли из повторного ИАР пройдены.
Регрессия: 186/186 PASS, три штатных проверки starter exit 0.
[Повторный ИАР RED](history/P7_IAR_RECHECK/AUDIT_P7_RECHECK.md) сохранён
для прежней ревизии. Независимая перепроверка исправления не выполнялась.

## Парный ИАР методологии и IQScope

[Отчёт](history/PAIR_IAR.md) дал RED для исходных upstream `3973aee` и
IQScope `d120c10`. U-01 и U-02 воспроизведены и исправлены в общих
инструментах. Блоки кода с отступом исключены из видимых Markdown-структур.
При неполной сверке архитектуры продолжаются независимые проверки уже
проверенных записей и evidence. Подтверждённый ERROR сохраняет exit 1,
отдельный SKIPPED сохраняет exit 2. U-03 закрыт обновлением README и AGENTS.

Проверки исходных fixtures ИАР на исправлении дали ожидаемый exit 1
в обеих копиях, включая одновременно ERROR и SKIPPED в tasks.py и
reviews.py. Все три штатных checker на чистых входных данных обоих
проектов прошли. Полная техническая регрессия — 191/191 PASS,
102.814 с. Поведенческие прогоны, продуктовые тесты IQScope и
CI не запускались. Отчёт RED сохраняется для исходных снимков; независимой
проверки исправления ещё не было. Локальные IQ-01–IQ-04 оставлены для
отдельного обсуждения владельцем.
