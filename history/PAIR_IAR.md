# Парный независимый инженерный аудит agent-driven-development и IQScope

| Поле | Результат |
| --- | --- |
| Upstream | **RED**, `3973aee2ed9815966bf6810f4efd91bb9320e100`, чистый checkout. Блокирующие U-01 и U-02 относятся к поставляемой методологии. |
| IQScope | **RED**, `d120c106f596db0792152c1e0cef7dcac702dadc`, чистый checkout. Те же U-01 и U-02 в перенесённом tooling, отдельно блокирующие IQ-01 и IQ-02 в практическом применении. |
| Scope | P0–P7, статический FULL по методологии и её переносу, с адресными read-only CLI проверками. Независимый от реализации проход. |
| Полномочия | Только диагностика и отчёт. Исправления, triage, изменение статусов, product build, CI, GDI, публикация, доступ к внешним источникам и агентские испытания исключены. |
| Точность ссылок | `U:` относится к корню upstream, `IQ:` — к корню IQScope. Точки в исходном коде и нормативы относятся к указанным SHA. |

Оба RED следуют из установленных дефектов. Из отчёта нельзя вывести результат поведенческих испытаний, работоспособность продукта на текущем HEAD или решение о закрытии P7. В IQScope исходный коммит переноса сохранил продукт, ADR и историю TODO_001 в проверенных границах. Основные локальные пробелы обнаружены после переноса, в первом продуктовом инкременте и его продолжении.

## Применённые нормы и метод

В upstream корневой `AGENTS.md:1–8,18–44,48–75` управляет разработкой самой методологии. Он отсылает к D1–D37, R10.1, I1–I6.2, ACOV-01–10 и §11, отделяет принятые design norms от результатов реализации и сохраняет P7 открытым. Корневой репозиторий не обязан содержать собственные managed TODO и REVIEW. Его downstream-контракт определяют `starter/AGENTS.md`, `starter/docs/development/` и поставляемые шаблоны. Прежние независимые аудиты и эксперименты — исторический контекст, с их собственными ревизиями и ограничениями.

В IQScope действуют `AGENTS.md:7–68,124–131`, общий playbook и проектные инженерные нормы, сборка, mode local CI, контракт 11.28 и относящиеся к работе ADR. Реестр Review Management не активирован. Отсутствие REVIEW/REVIEW_INVENTORY в этом состоянии допустимо. Разрешение на реализацию, закрытие, CI и передачу учитывалось по операциям. Для Help → About использовал записанное в PROGRESS поручение владельца как факт в дереве, без предположений о содержимом переписки.

Сравнил `U:starter/tools` с `IQ:tools` и `U:templates` с `IQ:templates` побайтово через `diff -rq`. Различий нет. Поэтому дефекты общих entry points в U-01/U-02 принадлежат upstream и одновременно присутствуют в развёртывании. Отдельно проверил заявленные проектные надстройки и фактические пути продукта. Рабочие деревья перед и после проверки чистые, включая ignored/untracked. Запись велась только в соседнюю папку evidence.

## Подтверждённые findings

### U-01 · HIGH · DEFECT · VERIFIED · блокирует оба verdict

**Нормативный маршрут и таблица L2 засчитываются, когда Markdown отображает их как код.**

- **Контракт.** ACOV-04/07, `U:TECHNICAL_CONTRACTS.md:602–615,632–637,770–786,807–841`; `U:starter/docs/development/DOCUMENTATION.md:162–180` и идентичный `IQ:docs/development/DOCUMENTATION.md:162–180`. Нужны видимые таблицы и реальные ссылки, а не примеры. Непосредственный вход из AGENTS в PLAYBOOK обязателен.
- **Места.** В обоих `tools/markdown_support.py:245–280,321–328` все строки вне fences доходят до inline lexer и выдаются как prose/link uses. Четыре отступа отдельного indented code block не проверяются. В обоих `tools/architecture_support.py:91–118` таблица извлекается из этих строк после strip, а `:569–617,775–786` считает ссылки в таких блоках прямыми маршрутами.
- **Воспроизведение.** Scratch `upstream-route`: единственную прямую ссылку `[PLAYBOOK](docs/development/PLAYBOOK.md#выбор-сценария)` из `U:starter/AGENTS.md:7` заменил на текст `PLAYBOOK`, а ссылку вынес в самостоятельный блок в конце с пустой строкой перед ним и четырьмя пробелами. `docs.py check` сообщил 29 документов, 0 errors/warnings/skips, exit 0. Scratch `iqscope-table`: всю таблицу ссылок `IQ:docs/architecture/systems/BUILD_INFO.md:34–41` после пустой строки поместил в блок с четырьмя пробелами. Проверка сообщила 113 документов, 0 errors/warnings/skips, exit 0. В первом случае у читателя исчез обязательный кликабельный вход, во втором исчезла собственно таблица L2. Это другой дефект, чем историческое исправление допустимых PLAYBOOK anchors.
- **Влияние.** Формальная проверка подтверждает отсутствующий навигационный маршрут и несуществующую структурную запись. Читатель не попадает в обязательный сценарий, а карта формально принимает фрагмент примера за L4/ADR/evidence.
- **Критерий устранения.** Обе отрицательные формы дают релевантную ERROR и exit 1. Настоящие прямые ссылки, валидные вложенные списки и таблицы принимаются, примеры и fenced/indented code не участвуют в navigation и structural tables.

### U-02 · HIGH · DEFECT · VERIFIED · блокирует оба verdict

**Неполная проверка одного TODO скрывает независимую доказанную ошибку другого TODO.**

- **Контракт.** `U:TECHNICAL_CONTRACTS.md:1028–1057,1089–1091`, `U:starter/docs/development/TOOLING.md` и `IQ:docs/development/TOOLING.md`, раздел «Диагностика и коды возврата». Integrity ERROR имеет приоритет над незавершённой проверкой, независимые нарушения сохраняются. Схема locator запрещает неизвестные поля. `IQ:docs/development/EVIDENCE_POLICY.md:136–147`.
- **Места.** `U:starter/tools/task_model.py:212–236` и `IQ:tools/task_model.py:212–236` смешивают допустимость продолжения с итоговым кодом всей операции. SKIPPED от `task_architecture.py:195–207` останавливает графы и даже запуск `EvidenceCatalog.structure`, независимо от валидности остальных records. `common.py:30–34` правильно приоритизирует уже собранные ошибки, но пропущенные проверками ошибки не попадают в diagnostics. Оба CLI используют один `TaskStore`.
- **Воспроизведение.** В scratch IQScope добавил в `todos/TODO_001_RESOURCE_BUDGET_CI/evidence/ACCEPTANCE.md` секцию `## Evidence Locators` с fenced JSON `{"unexpected": true}`. Оба CLI дали `ERROR: TODO_001: unknown fields: unexpected`, exit 1. Сохранив ошибку, изменил лишь `assessment` в отдельном TODO_002 с `#architecture-coverage` на `#architecture.coverage`. Оба CLI дают только `ACOV-UNAVAILABLE: TODO_002`, exit 2, а нарушение первого record исчезает. Upstream `tasks.py` на той же fixture тоже дал exit 2. Внешние файлы не читались.
- **Влияние.** Результат сообщает только недоступность, хотя в том же scope уже существует доказуемое нарушение целостности. Исправление одной диагностики может неожиданно открыть независимый дефект другого record. Дефект также относится к другим read-only запросам, использующим общий store. Воспроизведён случай `check`, а не все такие запросы.
- **Критерий устранения.** В комбинированном случае вывод содержит обе причины и exit 1. При одном действительно неподтверждённом anchor сохраняется SKIPPED/2. Неполные records сдерживают только реально зависящие от них проверки.

### IQ-01 · HIGH · CONTRACT_INCONSISTENCY · VERIFIED · блокирует IQScope

**У закрытого TODO_002 нет проверяемой Architecture Coverage и типизированной связи с применимым ADR-027.**

- **Контракт.** ACOV-05/09, `U:TECHNICAL_CONTRACTS.md:886–910,930–955`; `IQ:docs/development/TODO_MANAGEMENT_POLICY.md:100–113,125–136,189–195`, `IQ:docs/development/PLAYBOOK.md:373–390`. Closure требует содержательной двунаправленной оценки и всех применимых ADR. От checker ожидается только форма и проверка указанных ссылок.
- **Места и наблюдение.** `IQ:todos/TODO_002_BUILD_INFO/TODO.md:5–41,70–84` содержит CLOSED/Architecture Coverage PASS, но не `related_adrs`. `IQ:docs/architecture/systems/BUILD_INFO.md:34–41` уже связывает тот же scope со сборочным ADR-027. ADR Accepted и применим к CMake/CTest/presets (`IQ:docs/adr/ADR-027-build.md:3–16`). `tasks.py related-adr ADR-027` фактически вывел `Accepted` и `INFO: no related TODO records`, exit 0. Assessment повторяет scope и замысел. В нём нет сопоставления L1–L4 в обе стороны, точной проверенной ревизии или связи с результатами и границами evidence. Result и отдельный LOCAL дают SHA и gate evidence, но не фиксируют фактическую архитектурную сверку. Assessment по существу одинаков в исходном `8181c7f` (NOT_RUN) и при закрытии `7e3ecde` (PASS).
- **Влияние.** ADR impact query пропускает уже выполненный инкремент CMake. Закрытие сообщает PASS оценки, которую следующий проверяющий не может воспроизвести по сохранённому результату. Это downstream нарушение семантического gate, отдельно от формальных ошибок checker и от решения владельца о приёмке продукта.
- **Критерий устранения.** Документированная фактическая оценка по `8181c7f19d6a221a67a36cf76039dda94f5f8b06` или другому явно установленному target сопоставляет карту, L2/L3, API, CMake generator/target и архивный release entry point, тесты, доказательства и ограничения. Типизированная связь отражает действительное применение ADR-027 и видна read-only запросу. Статус gate основан на результате оценки и полномочиях, исходная продуктовая приёмка сохраняется как исторический факт.

### IQ-02 · HIGH · CONTRACT_INCONSISTENCY · VERIFIED · блокирует IQScope

**Help → About вошёл в продукт после TODO_002, но изменение отсутствует в маршруте согласования, карте и проверяемом handoff.**

- **Контракт.** ACOV-01/03/05/06, `IQ:AGENTS.md:15–34`; `IQ:docs/development/WORKFLOW.md:50–71,90–99,107–111`; `IQ:docs/development/PLAYBOOK.md:315–343,746–760`; `IQ:docs/architecture/contracts/SELF_BENCHMARK.md:38–54,111–122`. Scope, карта и фактический инкремент согласуются, существенное расхождение с принятым порядком фиксируется.
- **Места и наблюдение.** В коммите `2437598` `IQ:src/app/main.cpp:21–66,82–107` появился реальный Qt consumer с собственным окном, показом provenance и веткой smoke test. `IQ:CMakeLists.txt:131–146` вызывает его через `Viewer.Startup`, а `IQ:scripts/build_local_release.sh:34–39` исполняет через offscreen smoke. В `IQ:PROGRESS.md:22–31` есть поручение владельца, SHA и краткий итог, полный CI отмечен как невыполненный. В `IQ:todos/TODO_002_BUILD_INFO/TODO.md:47–51,75–76` About явно вне принятого scope. `IQ:TODO_INVENTORY.md:7–18` содержит только TODO_001/002 и сообщает отсутствие активных TODO. Существующий L2 `IQ:docs/architecture/systems/BUILD_INFO.md:14–16,24–41` относит About к будущим потребителям и адресует старое evidence. Сохранённый порядок 11.28 ставит SystemInfo перед минимальным меню, а L1 отводит SystemInfo статус Planned (`IQ:docs/architecture/SYSTEM_MAP.md:16–18`). Карта Viewer описывает иной scope (тайлы, waveform/LOD и измерения), поэтому её Planned сам по себе не ошибка.
- **Влияние.** По карте невозможно проследить действующего потребителя, а фактическое изменение не укладывается в ранее закрытый record. Из дерева нельзя восстановить согласованное исключение из 11.28 или решение о том, как именно обработан scope нового инкремента. Это вывод о документации и процессе, при наличии записи о поручении владельца.
- **Критерий устранения.** Отдельно прослеживается scope уже реализованного About, согласованное соотношение с порядком 11.28, относящиеся к нему L2/L3 и реальные entry points, точный target release smoke и пределы проверки. Обоснованно выбрать отражение в существующем механизме или самостоятельную регистрацию по итогам Reuse Gate. Не расширять задним числом приёмку TODO_002.

### IQ-03 · MEDIUM · VALIDATION_GAP · VERIFIED

**Compact evidence BuildInfo не связывает результаты значимых прогонов с оригиналами и точным рецептом.**

- **Контракт.** I6.2 и `IQ:docs/development/EVIDENCE_POLICY.md:57–69,80–112,175–199`; аналогичная upstream policy. Для значимого результата сохраняются применимые фактическая команда и рецепт, scope, target, limits и locator оригинала. Отсутствующий факт обозначается явно.
- **Места и наблюдение.** `IQ:todos/TODO_002_BUILD_INFO/evidence/LOCAL.md:3–15` сохраняет полный SHA, образ и его ID, результаты и SHA-256 release-бинарника. В записи нет точного invocation профиля CI, рецепта инкрементальной последовательности, пути к соответствующему логу либо run/manifest ID для трёх принятых gates. Присутствуют runner и release script, но одного имени скрипта мало для восстановления уже выполненного прогона и его оригинала. В проверенных compact records эти сведения и причина их отсутствия не найдены. Для сравнения `IQ:todos/TODO_001_RESOURCE_BUDGET_CI/evidence/ACCEPTANCE.md:3–27,60–69` сохраняет идентичность job и материалов, отдельно обозначает недоступный original plan.
- **Влияние.** Можно проверить согласованность записанного итога и сопоставить доказательства с областью старого SHA. Независимо проверить источник именно этих результатов, восстановить методику incremental test или подтвердить доступность оригиналов по записи нельзя. Это не опровержение заявленных результатов.
- **Критерий устранения.** Записать доступные реальные рецепты/вызовы и идентификаторы прогонов с версией оснастки и locator. Если данных объективно нет, явно описать пробел и согласованный способ оценки достаточности. Не создавать неизвестные идентификаторы или manifests задним числом.

### IQ-04 · MEDIUM · CONTRACT_INCONSISTENCY · VERIFIED

**Проектный checkpoint формулирует безусловный GDI push, общий handoff требует разрешения и допускает local-only.**

- **Контракт.** `IQ:docs/development/PLAYBOOK.md:54,735–760`: подтвердить полномочия, публикация только с разрешением, при отсутствии разрешения указать unpublished/local. `IQ:AGENTS.md:9–14,46–53` требует проектный workflow и проверку полномочий.
- **Места и наблюдение.** `IQ:docs/development/WORKFLOW_IQSCOPE.md:23–36` требует commit и немедленный GDI push на каждом checkpoint, включая завершение сеанса, без условия о полномочии. Там же говорится о временном checkout `/mnt/data/iqscope`; текущий audit checkout другой и не является доказательством применимости ограничения. `IQ:AGENTS.md:55–62,124–131` делает проектный документ обязательным. Отключение GDI CI в этой норме не отключает публикацию и не устраняет расхождение в permissions. Upstream общий WF-19 сохраняет ясную границу, а `U:AGENTS.md:48–50` отдельно требует поручение для публикации.
- **Влияние.** Для разрешённой локальной работы без разрешения публиковать два обязательных предписания дают разные действия при handoff. Не наблюдал ни попытки, ни факта неразрешённой публикации.
- **Критерий устранения.** Проектный checkpoint явно определяет, при каких разрешениях действуют cadence и push, как обозначать локальный результат и какое ограничение относится только к временной материализации.

### U-03 · LOW · CONTRACT_INCONSISTENCY · VERIFIED · upstream handoff

**Корневые краткие точки входа остановились раньше последнего документированного этапа.**

- **Контракт.** `U:AGENTS.md:9–17,41–47` требует актуального README-маршрута и фактического checkpoint с сохранением прежних результатов.
- **Места и наблюдение.** `U:README.md:64–67` ведёт только к раннему SELF_REVIEW и обобщает trials и ИАР как открытые. `U:AGENTS.md:70–71` тоже заканчивает практическую историю на повторном SELF_REVIEW и 173/173. `U:PROGRESS.md:319–364` уже фиксирует наблюдения по всем 12 сценариям на разных ревизиях, два scoped независимых RED, пять повторов и последний fix с ранее зафиксированной регрессией 186/186. Открыта перепроверка текущей ревизии и приёмка, результаты предыдущих этапов существуют. Они не принимались как результаты этого ИАР. IQScope checkpoint и migration map указывают на точный upstream SHA, этот дефект краткой навигации у них не повторяется.
- **Влияние и критерий устранения.** Новый исполнитель из краткого маршрута должен получить точную текущую границу, отличить повторную проверку от первого запуска и найти предыдущие отчёты. Сохранить исторические результаты и обновить только текущие краткие сведения и ссылки.

## Проверенное покрытие и ограничения

| Направление WF-21 | Метод и результат | Статус |
| --- | --- | --- |
| DOC_TO_CODE | Открыл L0, индексы, policies, шаблоны, WF и трассы к трём CLI, общему store, Markdown, architecture и evidence. IQScope — L1, карточки implemented/partial/planned, L3 и representative L4 source/test entry points. Зафиксирован разрыв BuildInfo/About. | COMPLETE в заявленном статическом scope |
| CODE_TO_DOC | Независимо от карты просмотрел деревья `tools`, `src`, `include`, `cmake`, `tests`, `scripts`, CI entry points и текущие changesets. Сопоставил public APIs/state owners, Qt composition и границы сборки с текстом. Подробные runtime инварианты вне текущей проверки. | COMPLETE в заявленном статическом scope |
| L1_L4 | Прямые ссылочные маршруты и отличие карты от фактических реализаций, статус planned/partial, типы refs, релевантность scope. Для SDR, ROI и live проверены документарные границы и отсутствие зарегистрированной реализации в просмотренных product paths. | PARTIAL: нет динамической проверки L4 |
| CONTRACT_SEMANTICS | Сопоставил исполняемые entry points с принятыми §1–11, workflow, BuildInfo 11.28, ADR-027, bounds продукта и CI. Адресно проверил отрицательные docs/record cases. | PARTIAL: проверены ключевые ветви, не перебирались все состояния и платформы |
| STATUS_EVIDENCE | TODO_001 историческая приёмка, TODO_002 принятие, gate results, связанные compact records, прежние независимые отчёты как контекст. Не проверял оригиналы внешних runs и применимость результатов на всём новом HEAD. | PARTIAL |
| NORMATIVE_ROUTES | Установлены обязательные пути, project overrides, WF selection и topology, прочитаны ключевые Required reading/Permissions/Checkpoints. Проверены критерии видимых link uses, диагностика и project handoff. | COMPLETE в заявленном статическом scope |
| ADR_TODO | Сравнил миграционные записи, schema и actual TODO, related-adr, scope и closure. В IQScope нет активированной REVIEW цепочки. Правила ADR, review gate и связи проверены по реализации и локальным нормативам. | COMPLETE в заявленном статическом scope |
| CHECKS | Шесть штатных read-only checks и три адресных статических control cases, сверка Git и файлов. Регрессионный suite, agent trials и внешние операции не запускались. | PARTIAL |

### P0–P7 и механизм-инвентарь

- **P0.** Принятые нормы сопоставлены с CLI control flow и runtime policy. Корневые design documents не трактовались как подтверждение реализации. Приоритет diagnostics расходится на P7→P5 границе (U-02).
- **P1–P2.** Core navigation из L0, playbook index WF-01–21, per-WF чтение, документационные индексы, L2 роль/anchor/статус, ADR naming, Markdown link uses и template delivery. Кодовая выборка от `docs.py:54–183` через `markdown_support` и `architecture_support` обратно к policy и schema. Подтверждён U-01. History и design root upstream вне scope штатного starter checker.
- **P3.** `tasks.py` → `TaskStore` → metadata/body/architecture/графы/cross-domain refs/inventory. Формальные требования жизненного цикла, NO auto-closure и READY, legacy и applicable ADR сопоставлены с TODO policy, WF-05–09 и реальными records. В IQScope TODO_001 корректно historical, TODO_002 имеет IQ-01. Write paths `new/index` изучены статически, запись в managed checkout не выполнялась.
- **P4.** `reviews.py` → общий store → `review_model.py`, проверка type/mode, target, previous_reviews, triage и reciprocal references, addenda/invalidation, профиль ARCHITECTURE_COVERAGE и условная активация. Нормы REVIEWER, Review policy и WF-10–18/21 сопоставлены с кодом и templates. Допустимое неактивированное состояние подтверждено обеими штатными командами; фактический external review exchange не проводился.
- **P5–P5.1.** Gate/assessment typed refs → `EvidenceCatalog` → структура → явное availability/hash. Прочитаны schema, path provenance, scoped traversal, отделение обычного check от external reads. Реальное подавление ошибки U-02. IQScope evidence и маршруты WF-08/09/20 оценены по сохранённым данным (IQ-03). WF-02/19 и проектный checkpoint дали U-03 и IQ-04.
- **P6.** Закрытие P6 владельцем и предыдущий GREEN ограничены своей ревизией. В текущем аудите проверены целостность снимков, coexistence CLIs, документарный lifecycle, повторяемые отрицательные случаи; полный regression suite и повторные независимые агентские trial runs не запускались.
- **P7.** Для upstream архитектурной фактической выборкой были 12 Python-модулей и их entry points, что сопоставлено с таблицей внутренних модулей в `starter/docs/development/TOOLING.md`. Пустой L1 шаблона не является заявлением о покрытии Python самого upstream. Для IQScope фактическая выборка из CMake/source/test/scripts: учёт и Linux procfs; координаты; FFT, STFT, window и выборочный FFT; диапазонный IO, sidecar codec и Qt store; logging queue, Qt bridge/settings; Version/BuildInfo и Qt entry point, CMake provenance и release scripts. Отдельно сверены плановые cache/scheduler/pool, ROI, Viewer, SDR, recording и benchmark без подстановки выполненного scope. Ключевое расхождение — реальный About и его отсутствующий route с TODO/assessment (IQ-02). Проверенные сохранённые результаты говорят о соответствующем SHA и инкременте, без экстраполяции на весь checkout.

### Миграция IQScope и исторические решения

1. Сверены baseline `c179909de9d44a0a9c343f08fc83c7d9c498594e`, commit переноса `1f74717e2bfc3984a81574fcf95f43e98162ee7b`, заявленный upstream и текущий SHA. `git diff --name-status` baseline → перенос показывает только workflow, docs, templates, tools и metadata TODO_001. Адресный diff по продуктовым путям, CMake, скриптам, CI, ADR, requirements, evidence TODO_001 и inventory пуст. Последующие продуктовые/CI commits анализировались отдельно, к чистоте переноса они не относятся.
2. У TODO_001 единственная правка при переносе — `architecture_coverage: UNASSESSED/NOT_RUN` с полным реальным baseline, без подмены SHA исторической приёмки. Тела задач, gates, утверждение владельца и evidence сохранены; scope новой приёмки из legacy не выведен. `tasks.py/reviews.py check` выдали ожидаемое `ACOV-TODO-LEGACY` и exit 0. ResourceBudget в карте остаётся Partial, что соответствует отделению базового бюджета от будущей интеграции.
3. `docs/migration/P7.md` сохраняет происхождение 0.1, предыдущий P6 и новый P7/1. Текущие роли IQScope, read-only IQ, ограничение ресурсов, инженерные границы, запрет менять lora-sack и текущий Docker/act маршрут доступны из AGENTS и development index. Целевой CI — локальный `quick/full`, исторические GDI job evidence имеют ограниченный исторический scope. Сверка прежней миграции 0.1 ограничилась историческими ссылками и картой, без повторного полного аудита переносов всех старых Markdown-секций.
4. `git diff` от принятого `8181c7f` до текущего HEAD показывает, что CMake, core/include, генератор, tests/cmake, BuildSmokeTest и release script в проверенном scope BuildInfo не изменились. Позднее изменились app `main.cpp`, CI wiring и документация. Значит старый BuildInfo result по-прежнему адресует исходный инкремент, но не подтверждает принятие About, текущего CI wiring или всего текущего HEAD.
5. Неподтверждённые испытания явно ограничивают M7 acceptance по `U:MIGRATION.md:324–339`. Документарная сохранность успешна в проверенных границах, полная приёмка миграции остаётся открытой.

## Команды и первичные результаты

Штатно выполнено `python3 -B <root>/tools/{docs,tasks,reviews}.py --root <root> check`, отдельно для каждого инструмента и дерева.

| Корень | docs | tasks | reviews |
| --- | --- | --- | --- |
| upstream/starter | 29 Markdown, 0 errors/warnings/skips, exit 0 | 0 TODO, exit 0 | Не активирован, 0 REVIEW, exit 0 |
| iqscope | 113 Markdown, 0 errors/warnings/skips, exit 0 | 2 TODO, legacy warning TODO_001, exit 0 | Не активирован, 0 REVIEW, legacy warning TODO_001, exit 0 |

Дополнительно `python3 -B iqscope/tools/tasks.py --root iqscope related-adr ADR-027` вывела Accepted, без связанных TODO. В U-01/U-02 использованы копии в `evidence/scratch`, команды того же класса `check`. Эти контроли проверяют формальные утверждения, не являются поведением агента или продуктовым тестом. `git status --porcelain --ignored --untracked-files=all` по обоим исходным checkout после проверки пуст. Ни один finding не устранён этой работой.
