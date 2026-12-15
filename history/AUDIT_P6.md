# Независимый инженерный аудит P6

**Verdict RED · IMPLEMENTATION_ENGINEERING_AUDIT · INDEPENDENT · 2026-12-15**

Предоставленный снимок имеет дефекты формальной проверки, которые блокируют техническую готовность P6. Явная проверка evidence может завершиться с кодом 0, пропустив заявленный артефакт. REVIEW inventory может представить отзыв без доказательств как завершённый triage. Оба эффекта воспроизведены штатными CLI. Штатный набор прошёл 74/74.

## Scope

В области аудита все десять модулей starter/tools, шесть тестовых файлов, поставляемые политики, формы записей, интеграция Architecture, TODO, REVIEW и Evidence, местный жизненный цикл и документированные сценарии P6. Методика и формат выводов взяты из [REVIEWER](../starter/docs/development/REVIEWER.md). Нормативная база — принятые D1–D37, R10.1, I1–I6.2, реализуемые интерфейсы и схемы P0, принятые границы P6/P7. Исторические материалы использовались для установления происхождения требований и заявленного состояния. [TODO design](../TASK_MANAGEMENT_DESIGN.md), [Review design](../REVIEW_MANAGEMENT_DESIGN.md), [Integration Analysis](../INTEGRATION_ANALYSIS.md), [Technical Contracts](../TECHNICAL_CONTRACTS.md), [Validation](../VALIDATION.md).

**Target** — предоставленные файлы проекта `dreamworkerln/agent-driven-development` в каталоге `agent-driven-development-3af573a`. Git metadata в каталоге отсутствует, `.git` пуст, `git rev-parse HEAD` возвращает 128. SHA-256 отсортированного манифеста SHA-256 76 исходных файлов с относительными путями от `./` равен `ead0804c9d06998f579a82801b6ed09904d07925e8a959815afdcd89c74f73c6`. Все четыре blob ID, приведённые в VALIDATION для P6 remediation, совпали с `git hash-object` на предоставленных файлах. Это идентифицирует содержимое проверенных файлов и подтверждает соответствие этих четырёх файлов описанному кандидату. Git commit, ref, clean/dirty и полный BASE..TARGET не установлены. Указанный в VALIDATION предшествующий base `7f203cf04c893172f136a84696630b6317f85a49` известен только по документу. Origin дефектов указан UNKNOWN.

## Audit Coverage

| Direction | Method / scope | Status | Evidence / limitations |
| --- | --- | --- | --- |
| Архитектура, ownership, инварианты | Трассировка всех entry points и общих Markdown, record, graph, evidence, snapshot helpers | COMPLETE | Проверены границы ответственности, общая модель и дублирующиеся трактовки ссылок. F001, F002, F006 |
| Функциональная семантика и полнота | Сверка схем, переходов, optional activation, inventory, archive, triage, review history и уровней evidence. Штатные тесты и CLI-контрольные пары | PARTIAL | Покрыты все подсистемы. Полная комбинаторика метаданных и статусов не исчерпана. F001–F005 |
| Ошибки, частичные отказы, сохранность, конкуренция | Негативные fixtures, штатные гонки discovery/index, инъекция отказа при создании main file, чтение путей записи и критических секций | PARTIAL | Реальные аварийные остановки, многопроцессный stress, Windows и смена FS во время проверки не проверены |
| Регрессии и совместимость | Семь legacy документационных тестов, шесть малых P6 integration tests, сверка четырёх blob ID | PARTIAL | Runtime Linux/Python 3.12.3. Историческая атрибуция и дифференциальная проверка исходного base невозможны по поставке |
| Тесты, чувствительность, диагностика | Полный unittest, subprocess CLI, парные воспроизведения, точечные мутации во временных копиях | PARTIAL | Достаточно для обнаруженных дефектов. Мутации точечные, обзор не даёт общего mutation score |
| TOOLING, PLAYBOOK, политики, шаблоны | Сверка маршрутов, перечня команд, выходов, границ полномочий и примеров с исполнением | PARTIAL | Ручной обмен пакетами и переносимость рабочих сценариев рассмотрены по документам и тестам. Полный повтор транспортной репетиции не выполнен |
| Сопровождение, сложность, нагрузка на контекст | Анализ зависимостей, повторных чтений, размеров контекста и маршрутов, две размерности fixture | PARTIAL | Техническое измерение времени локальных CLI. Поведение нового агента в реальном проекте не измерялось. F006, F007 |
| Натурный пилот, продуктовые репозитории, публикация, CI | Граница задания и принятый P6/P7 | OUT_OF_SCOPE | IQScope и LoRa Chatter не затронуты. Аппаратные сценарии и security/pentest не входили в ИАР |

## Validation

- Linux x86_64, ext4, Python 3.12.3. `PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v` — 74/74 PASS за 19,963 с. Включает subprocess fixtures с пробелом и кириллицей в root, lifecycle, архив, stale inventories, миграцию старых записей и потерю внешнего оригинала.
- `python -B starter/tools/<tool>.py --root starter check` — все три exit 0. Docs проверил 29 документов, 0 errors/warnings/skips. TODO inventory пуст и корректен. REVIEW не активирован, INFO. Все 19 subcommand help и три верхнеуровневых help вернули 0.
- Синтаксический разбор 16 файлов через `ast.parse(..., feature_version=(3, 9))` прошёл. Runtime Python 3.9, 3.12.15 и Windows не проверены.
- Инъекция `OSError` на первом `Path.open('x')` в `create_record` оставила новый каталог без основного файла. Операция сообщила точный путь и `partial creation`, следующий check обнаружил `missing main file`, exit 1. Это наблюдаемое поведение задокументированного частичного отказа. Исключительный mkdir и повторная проверка дубликата защищают существующий файл и сообщают об обнаруженном конфликте разных slug. Оптимистические перепроверки index защищают в проверенных случаях изменения входов до replace. CAS и межфайловая атомарность вне обещанных гарантий.
- Дополнительный отрицательный fixture с `execution: []` и TRACKED-ссылкой дал формальную ошибку в обоих CLI без traceback. Исторический импорт с неизвестным status и сохранившимся GREEN, на который ссылается CLOSED, дал WARNING. Зависимая задача оставалась технически READY по статусу CLOSED. Эта проверка подтверждает разделение исторического состояния и текущего инженерного решения. По одному снимку нельзя определить, когда был записан PASS. Такое предупреждение требует impact review и не доказывает новую приёмку.
- `tasks.py new` с `--description '[Details](missing.md)'` создал запись, `tasks.py index/check` прошли, `docs.py check` дал 1. Это наблюдаемая граница формальных проверок. TOOLING требует отдельный docs check и не обещает полный архитектурный аудит при создании записи.
- Три изолированные мутации, каждая с запуском всех 74 тестов. Удаление guard совместимости verdict вызвало 1 failure. Удаление передачи INVALIDATED из addendum вызвало 4 failures, включая cross-CLI lifecycle. Удаление `## Validation` из списка разделов evidence discovery оставило 74/74 PASS. Последний результат устанавливает конкретный пробел чувствительности, а не дефект текущей ветки.
- Штатные проверки существования и hash работают на известных typed/inline рёбрах, при пропавшем внешнем оригинале история сохраняется. Отдельная подмена только формы записи ссылки в F001/F002 меняет результат запроса при том же смысле ссылки. Это контроль на производственном коде, который существующие fixtures не покрывают.

## Findings

### F001 — Evidence с reference link выпадает из выбранной цепочки

| Severity | Confidence | Type | Origin | Acceptance blocking |
| --- | --- | --- | --- | --- |
| HIGH | VERIFIED | DEFECT | UNKNOWN | Да |

**Location** — [evidence_support.py:123](../starter/tools/evidence_support.py#L123), [evidence_support.py:199](../starter/tools/evidence_support.py#L199), [markdown_support.py:136](../starter/tools/markdown_support.py#L136).

**Governing Contract** — обход ссылок на compact evidence из Evidence/Validation и finding Evidence labels, проверка выбранных артефактов, код 2 при недоступной запрошенной проверке. Формат reference definitions входит в объявленную поддержку Markdown. [Technical Contracts §6–8](../TECHNICAL_CONTRACTS.md), [Evidence Policy §5](../starter/docs/development/EVIDENCE_POLICY.md).

**Failure Scenario** — в TODO под `## Evidence` стоит `[Result][result]`, а под `## Notes` — `[result]: result.md`. В `result.md` находится корректный external run locator. CLI привязывает ссылку к строке объявления и отбрасывает её, потому что строка за пределами Evidence. При этом docs checker отдельно видит и проверяет destination.

**Impact** — ранее применённая или согласованная оснастка и оригинал REVIEW могут фактически оказаться недоступными, при этом явно запрошенная проверка завершится 0 и заявит об отсутствии артефактов. Обход Markdown-ссылок в evidence и поиск также используют общий низкоуровневый результат без разрешения reference usage.

**Evidence** — fixture на копии starter. `tasks index`, `docs check`, `tasks check` вернули 0. `tasks evidence TODO_001 --hash` вернул 0 с `INFO: no declared artifacts; no artifact integrity check applicable`. Замена только `[Result][result]` на `[Result](result.md)` дала 2 и `experiment_journal: storage not configured`.

**Acceptance Criteria** — обе формы одной ссылки в поддерживаемом Markdown приводят к одному набору evidence с одинаковыми diagnostics/exit. Положение определения за пределами Evidence не меняет область обхода. Без mapping выбранный run даёт 2, с целым артефактом и верным digest — 0, с отсутствующим объявленным артефактом или mismatch — 1. Неиспользованные определения вне evidence не расширяют выборку. Проверить TODO и REVIEW.

### F002 — Обычная Markdown-ссылка с code span в подписи пропадает

| Severity | Confidence | Type | Origin | Acceptance blocking |
| --- | --- | --- | --- | --- |
| MEDIUM | VERIFIED | DEFECT | UNKNOWN | Да |

**Location** — [markdown_support.py:101](../starter/tools/markdown_support.py#L101), [markdown_support.py:136](../starter/tools/markdown_support.py#L136), [docs.py:94](../starter/tools/docs.py#L94).

**Governing Contract** — D1–D10 и §8 P0 предусматривают проверку обычных ссылок на документы и исходники, с исключением кода внутри inline examples. [Documentation](../starter/docs/development/DOCUMENTATION.md), [Technical Contracts](../TECHNICAL_CONTRACTS.md), [Tooling](../starter/docs/development/TOOLING.md).

**Failure Scenario** — типичная ссылка на API или файл оформлена как ``[`missing.py`](missing.py)``. Удаление inline code превращает label в пустой. Затем LINK требует хотя бы один символ в label.

**Impact** — docs check пропускает битые ссылки, использованные как точка входа к исходнику или проверке. Общий scanner имеет тот же эффект для evidence: code span в label может скрыть нужное ребро.

**Evidence** — по очереди добавлены Markdown-ссылки с одинаковым destination в `docs/README.md` копии starter. Вариант с code span дал 0, 29 документов без errors/skips. `[missing.py](missing.py)` дал 1 с `missing target`.

**Acceptance Criteria** — ссылка с code span в подписи проверяется по тому же destination, что и ссылка с текстовой подписью. Строка с целиком заключённым в code span фрагментом Markdown остаётся литералом. Те же правила действуют в проверках Evidence и на пути к архитектурной документации.

### F003 — REVIEW gate принимает INCONCLUSIVE при любом verdict

| Severity | Confidence | Type | Origin | Acceptance blocking |
| --- | --- | --- | --- | --- |
| MEDIUM | VERIFIED | DEFECT | UNKNOWN | Нет |

**Location** — [review_model.py:328](../starter/tools/review_model.py#L328).

**Governing Contract** — совместимость результата прямого REVIEW gate с verdict. Опубликованное отображение GREEN → PASS, RED → FAIL, INCONCLUSIVE → INCONCLUSIVE, NOT_ISSUED → NOT_RUN. [Review Policy](../starter/docs/development/REVIEW_MANAGEMENT_POLICY.md), [Technical Contracts §3](../TECHNICAL_CONTRACTS.md).

**Failure Scenario** — напрямую сослаться из обязательного gate IMPLEMENTED-задачи на COMPLETE GREEN и записать `result: INCONCLUSIVE`. Реализация явно допускает это значение независимо от verdict.

**Impact** — текущее машинное представление gate может расходиться с конкретным REVIEW, включая утрату различия между FAIL и INCONCLUSIVE в агрегате. Эта ветка сама по себе не даёт ложный PASS. Инженерная оценка применимости к другой ревизии остаётся отдельным действием.

**Evidence** — прямая ссылка на COMPLETE GREEN с INCONCLUSIVE прошла оба index и все три check, exit 0. Unit test проверяет другое расхождение и чувствителен к полному удалению guard. F003 показывает пропущенную клетку матрицы.

**Acceptance Criteria** — обе domain checks одинаково проверяют опубликованную матрицу для прямых ссылок, включая INCONCLUSIVE с GREEN, RED, NOT_ISSUED. Если нужен отдельный режим «ревью выдало verdict, применимость к кандидату не установлена», согласовать его отдельно и показать способ записи основания, не меняя исходный verdict.

### F004 — RETRACTED без evidence отображается как завершённый triage

| Severity | Confidence | Type | Origin | Acceptance blocking |
| --- | --- | --- | --- | --- |
| HIGH | VERIFIED | INCOMPLETE_IMPLEMENTATION | UNKNOWN | Да |

**Location** — [review_model.py:155](../starter/tools/review_model.py#L155), [review_model.py:206](../starter/tools/review_model.py#L206), [reviews.py:132](../starter/tools/reviews.py#L132).

**Governing Contract** — R7 и §5 P0 требуют основания и evidence для RETRACTED. COMPLETE triage означает все обоснованно разрешённые dispositions. Отдельный текст или ссылка допустимы. [Review Design](../REVIEW_MANAGEMENT_DESIGN.md), [Review Policy](../starter/docs/development/REVIEW_MANAGEMENT_POLICY.md), [Technical Contracts](../TECHNICAL_CONTRACTS.md).

**Failure Scenario** — исходный отзыв RED содержит F001. Добавить единственное `{"F001":{"disposition":"RETRACTED","reason":"Rechecked"}}` без результата проверки, подтверждающего ссылки или пояснения в тексте. Тот же parser применяет общий тест непустой строки для NO_ACTION и RETRACTED.

**Impact** — finding исчезает из рабочего списка triage, а inventory выдаёт COMPLETE без следа проверенного опровержения. Исторический RED сохраняется. При передаче работы агент может не вернуться к unresolved scope, если пользуется очередью.

**Evidence** — `reviews index` и `reviews check` вернули 0. В строке inventory было `RED | … | 1 | COMPLETE`. `reviews triage` вернул 0 и пустой список.

**Acceptance Criteria** — фикстура с одной формальной причиной и отсутствующим свидетельством не выдаёт COMPLETE и не скрывает finding из диагностики действий. Явно привязанная ссылка на проверяемое evidence или идентифицируемое in-record обоснование проходят структурную проверку. Сохраняются исторический finding и verdict. Достаточность свидетельства оценивается инженерно, без проверки «правдивости» свободного текста.

### F005 — Нормализованный COMPLETE принимает незаписанные findings как ноль

| Severity | Confidence | Type | Origin | Acceptance blocking |
| --- | --- | --- | --- | --- |
| MEDIUM | VERIFIED | INCOMPLETE_IMPLEMENTATION | UNKNOWN | Нет |

**Location** — [review_model.py:175](../starter/tools/review_model.py#L175), [review_model.py:183](../starter/tools/review_model.py#L183), [review_model.py:204](../starter/tools/review_model.py#L204).

**Governing Contract** — COMPLETE требует structured findings или явное указание их отсутствия. Исходные неструктурированные утверждения допустимы для явного исторического импорта по I5. [Review Policy](../starter/docs/development/REVIEW_MANAGEMENT_POLICY.md), [Technical Contracts §4–5](../TECHNICAL_CONTRACTS.md).

**Failure Scenario** — в свежем COMPLETE вставить под `## Findings` только обычный абзац «A reproducible blocking failure was found.». Любой непустой абзац удовлетворяет fallback `body_section`.

**Impact** — отчёт теряет обнаруженный дефект для triage/backlinks. Inventory сообщает 0 и NOT_REQUIRED, хотя запись хранит finding только как прозу. Checker не должен решать, какой verdict следует из смысла текста. Он может установить, что заявленная форма отчёта отсутствует.

**Evidence** — `reviews index/check` приняли свежую запись без `imported_from` и с указанным абзацем, exit 0. Inventory показал `GREEN | … | 0 | NOT_REQUIRED`.

**Acceptance Criteria** — канонический свежий COMPLETE без F-ID требует узнаваемой декларации об отсутствии findings или диагностики неполной формы. Завершённый отчёт с valid F-ID и явный неполный исторический импорт сохраняют свои различия. Для импорта произвольный исторический текст не превращается в структурированные findings и счётчик не выдаётся за покрытие исходного отчёта.

### F006 — Адресные read-only команды требуют глобально корректного состояния

| Severity | Confidence | Type | Origin | Acceptance blocking |
| --- | --- | --- | --- | --- |
| MEDIUM | VERIFIED | TECHNICAL_DEBT | UNKNOWN | Нет |

**Location** — [tasks.py:36](../starter/tools/tasks.py#L36), [reviews.py:92](../starter/tools/reviews.py#L92), [task_model.py:126](../starter/tools/task_model.py#L126), [task_model.py:151](../starter/tools/task_model.py#L151).

**Governing Contract** — TOOLING прямо разрешает остановку read-only запросов при общих ошибках. Progressive disclosure и WF-02/WF-20 дают основание проверить практические последствия такого поведения. Это предложение по улучшению, а не нарушение правила TOOLING. [Documentation](../starter/docs/development/DOCUMENTATION.md), [Tooling](../starter/docs/development/TOOLING.md), [Playbook](../starter/docs/development/PLAYBOOK.md).

**Failure Scenario** — `tasks show TODO_001` останавливается из-за относительной ссылки в `## Evidence` несвязанного REVIEW. `reviews pending` и `tasks show` читают и валидируют оба домена целиком. `TaskStore` одновременно владеет discovery, TODO inventory, REVIEW validation, snapshot, графами, progress и evidence. Markdown и reservations местами читаются и разбираются повторно.

**Impact** — усложняется диагностика и восстановление. Даже при известном ID агенту приходится переключаться на несвязанную область или искать файл вручную. Вывод глобальных diagnostics расширяет контекст. При этом глобальная проверка перед записью и защита readiness от ошибок графа имеют самостоятельный смысл.

**Evidence** — корректный TODO и несвязанное REVIEW с битой Evidence-ссылкой: `tasks show TODO_001` вернул 1 и только ошибку REVIEW. В одноразовом синтетическом замере с 1 и 1000 небольших TODO соответственно `tasks show` занял 0,116 и 1,480 с, `reviews pending` 0,102 и 1,489 с. Это свидетельство зависимости от размера соседнего домена, без утверждения о допустимом пороге или памяти.

**Acceptance Criteria** — если изменение согласовано, адресный show выдаёт корректный выбранный record при дефекте соседней записи, а evidence проверяет выбранную документированную цепочку. Ошибки, от которых зависит выбранный результат, сохраняют диагностику. Полные check, записи и readiness сохраняют применимые межсистемные инварианты. Проверить на двух записях с независимой ошибкой и на ошибке внутри выбранной цепочки. Переиспользовать существующие parsers и graph checks.

### F007 — Обязательная карта checkout отстаёт от фактической фазы

| Severity | Confidence | Type | Origin | Acceptance blocking |
| --- | --- | --- | --- | --- |
| LOW | VERIFIED | CONTRACT_INCONSISTENCY | UNKNOWN | Нет |

**Location** — [AGENTS.md:27](../AGENTS.md#L27), [README.md:15](../README.md#L15), [PROGRESS.md:26](../PROGRESS.md#L26), [VALIDATION.md:282](../VALIDATION.md#L282).

**Governing Contract** — собственный AGENTS считает README актуальным маршрутом, PROGRESS — checkpoint, а старые design assertions хранит как историю. Starter требует единый нормативный источник и progressive disclosure. [AGENTS](../AGENTS.md), [Documentation](../starter/docs/development/DOCUMENTATION.md).

**Failure Scenario** — обязательный AGENTS сообщает, что реализация R10.1 впереди, позднее в том же файле перечисляет уже реализованные CLI. README даёт P5/P5.1 как последнюю выполненную часть, хотя PROGRESS и VALIDATION фиксируют локальные P6 remediation и 74/74.

**Impact** — агент может заново искать реализацию уже поставленного инструмента или повторить часть закрытой работы P6. Эффект на time-to-context в P7 не измерялся.

**Evidence** — прямое сравнение перечисленных документов и работающих entry points. P6 действительно открыт, но позиция внутри фазы и готовность CLI расходятся в обязательной навигации.

**Acceptance Criteria** — новый читатель по AGENTS/README без чтения исторических design records находит актуальные три CLI, выполненные P6 проверки и оставшийся acceptance gate. PROGRESS/VALIDATION сохраняют подробности, как единая ссылка на фактические проверки. Новые разделы управления фазами для этого не нужны.

### F008 — Набор тестов допускает полную потерю evidence из Validation

| Severity | Confidence | Type | Origin | Acceptance blocking |
| --- | --- | --- | --- | --- |
| MEDIUM | VERIFIED | VALIDATION_GAP | UNKNOWN | Нет |

**Location** — [evidence_support.py:123](../starter/tools/evidence_support.py#L123), [test_evidence.py:186](../tests/test_evidence.py#L186), [test_integration.py:96](../tests/test_integration.py#L96).

**Governing Contract** — §6 и §9 P0, опубликованный маршрут discovery из Evidence и Validation, требование P6 к интеграционным и отрицательным проверкам. [Technical Contracts](../TECHNICAL_CONTRACTS.md), [Evidence Policy](../starter/docs/development/EVIDENCE_POLICY.md).

**Failure Scenario** — удалить из scan только имя секции Validation, оставив Evidence, typed links и finding labels. Результаты, достижимые исключительно из Validation, выпадают из explicit evidence.

**Impact** — зелёный suite совместим с регрессией, которая возвращает 0 без проверки выбранных артефактов. Существующее покрытие других входов discovery остаётся полезным.

**Evidence** — во временной копии заменено только `('Evidence', 'Validation')` на `('Evidence',)`. Полный suite сохранил 74/74 PASS. Две контрольные мутации в review validation были обнаружены, см. Validation выше.

**Acceptance Criteria** — fixture содержит compact result, достижимый исключительно из Validation. Явная evidence-команда достигает его locator и возвращает ожидаемый код при недоступном и доступном артефакте. При удалении только Validation из discovery как минимум один тест стабильно падает.

## Assessment

F001, F002 и F004 требуют устранения до технической готовности P6. Первые два связаны с общим способом получения ссылок из Markdown. Исправление в общей модели должно сохранить поддерживаемый поднабор синтаксиса и границы обхода. F004 относится к структуре triage и не требует передавать checker инженерное решение об отзыве finding.

Отдельная архитектурная проблема видна на границе Markdown и evidence. `Markdown.destinations` хранит позицию обнаруженного destination, а Evidence пытается повторно восстановить его смысл по диапазону строк. Поиск и docs используют тот же набор для других целей. Тот факт, что общий parser переиспользуется, здесь полезен для совместимости, но не обеспечивает одну семантику «ребро, использованное в разделе». Оба дефекта ссылок показывают, где проверки должны проверять поведение от Markdown input до результата CLI.

TOOLING и PLAYBOOK в основном совпадают с реализованными командами, отказом от автоматических переходов, ручным архивированием, разделением ordinary check и внешней проверки, а также явной активацией REVIEW. Отдельный package manifest и locator manifest выполняют разные документированные роли. Автоматического импортера контракт не требует. Политики о независимости review, scope, допустимости evidence и точной хронологии closure по необходимости остаются инженерными. Отсутствие автоматического доказательства этих фактов не классифицировано как дефект.

Главный риск бюрократии на уровне starter — повторная навигация через onboarding/checkpoint, сценарий, TOOLING и несколько полных политик при одной адресной операции. Только PLAYBOOK и TOOLING насчитывают около 4,6 тыс. слов, но AGENTS маршрутизирует к нужным разделам. Код местами принуждает открыть соседний домен даже при такой адресной навигации (F006). Полезность общего DoD, dedup и точных checkpoints для нового агента остаётся проверяемой гипотезой P7. Число страниц и команд само по себе не основание отменять уже согласованные правила. Новые обязательные регламенты по итогам этого аудита не предложены.

## Limitations

Не проводились натурный запуск P7, сравнение BASE..TARGET и повтор полного ручного Review Exchange. Управляемые проверки отказов и парные сравнения выполнены в одноразовых каталогах. Изменён только этот отчёт. Исходники, тесты и методология сохранены, TODO и REVIEW-ID не создавались. Git commit и публикация не выполнялись.
