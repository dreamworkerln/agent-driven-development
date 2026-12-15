# Повторный независимый ИАР P6 · 2026-12-15

**RED. P6 закрывать нельзя.** Два подтверждённых пути к exit 0 при пропуске заявленного evidence, включая регрессию F001 этого отчёта. Отдельно обнаружена ложная блокировка корректного TODO.

## Scope

IMPLEMENTATION_ENGINEERING_AUDIT, INDEPENDENT, второй проход. Объект dreamworkerln/agent-driven-development, master, чистый HEAD `21edb273bc27334f3d9fe8c2999f552472f6aba2` до добавления отчёта. Проверены итоговое дерево и изменения от `3af573a`. Предыдущий проход — [AUDIT_P6.md](AUDIT_P6.md), далее IAR1. [SELF_REVIEW и заявления об исправлениях](../VALIDATION.md) далее SR. Они были доступны с начала проверки. Выводы основаны на собственных запусках и чтении реализации. Нумерация ниже локальна. В репозитории методологии нет bootstrap REVIEW, поэтому сохранён формат отдельного отчёта с явными ссылками на историю.

## Governing Contracts

[Условия P6](../VALIDATION.md), [технический контракт](../TECHNICAL_CONTRACTS.md), [операции CLI](../starter/docs/development/TOOLING.md), [evidence](../starter/docs/development/EVIDENCE_POLICY.md), [TODO](../starter/docs/development/TODO_MANAGEMENT_POLICY.md), [review](../starter/docs/development/REVIEW_MANAGEMENT_POLICY.md). Критичен фактический состав проверяемой цепочки. Успех структурной проверки не подтверждает доступность оригинала.

## Audit Coverage

| Направление | Метод и границы | Статус | Результат |
|---|---|---|---|
| Архитектура и инварианты | Прослежены Markdown → record → TaskStore → review и EvidenceCatalog → ArtifactChecker, разделение structure и explicit | PARTIAL | Два разных определения границы одного поля, F002 |
| Функциональность и интеграция | Три CLI, оба домена, gate matrix, new/index/check/show/evidence, выделение AC и выбор рёбер | PARTIAL | F001–F003, не исчерпаны сочетания состояний |
| Ошибки, сохранность данных, повторный запуск | Тесты stale/recheck, atomic replace, dirty new, archive, CRLF, ручной inventory, снимки до/после check, повтор index | PARTIAL | В проверенных случаях сохранность подтверждена, пропуск ошибок внешнего evidence воспроизведён |
| Пути и внешние данные | Проверка разрешения ссылок, symlink, циклов, выбора manifest, отсутствия mapping, подмены байтов и удаления | PARTIAL | Hash работает для найденных рёбер. F001/F002 происходят до чтения артефакта |
| Тесты и регрессии | Два полных запуска, чтение новых сценариев, четыре изолированные мутации и дополнительные контрольные пары | COMPLETE | В пределах описанных запусков. Нет общего mutation score |
| История и повторная приёмка | Git, digest, сравнение версий, маршруты, triage, reassessment, invalidation | COMPLETE | Для доступных снимков и отчётов, см. ниже |
| Масштаб, сопровождение, контекст | Тест большого графа и циклов, локальный show при посторонней ошибке, чтение маршрутов | PARTIAL | IAR1 F006 подтверждён. Нагрузочные замеры не повторялись |
| Реальный пилот, CI, другие ОС | Вне задания | NOT_CHECKED | Нет вывода о практической приёмке P7 |

## Validation

Linux, Python 3.12.3. Отдельные распаковки git archive. В каждой из корня `python3 -m unittest discover -s tests` — 74/74 за 18,427 с на 3af573a и 85/85 за 29,559 с на объекте. На объекте `python3 starter/tools/<tool>.py --root starter check` для docs/tasks/reviews дал 0, 29 Markdown без ошибок и пропусков, пустые домены. Вызов docs из корня без --root проверил сам репозиторий методологии и дал 3 ошибки, этот запуск не является проверкой starter. git diff --check 3af573a HEAD чист.

Для независимых проб использован IntegrationTest из [test_integration.py](../tests/test_integration.py), setUp с временным starter, write/task/review, CLI из корня fixture. Ниже result.md рядом с основной записью содержит H1 Result и результат `locator_section({'runs':[run_locator()]})`, mapping отсутствует. Для каждой пары F001/F002 выполнены соответствующий index и все три check с exit 0, включая проверку неизменности файлов. Затем отдельно evidence ID --hash. Наличие единственного пути существенно.

Четыре мутации только production-файлов в одноразовых копиях fixture, исходные тесты неизменны. Каждая обнаружена отдельно.

| Мутация | test_audit_* | Наблюдение |
|---|---|---|
| Удалить Validation из compact_links | validation_only_discovery | 0 вместо 2, no declared artifacts |
| Пропустить выдачу usage на строках с [ReF] | reference_and_code_label_evidence_integrity | 0 вместо 2 |
| Разрешить RETRACTED без evidence через continue | retraction_requires_linked_evidence | исчезла целевая диагностика, осталась ошибка отсутствующего inventory |
| Не добавлять linked AC в acceptance_criteria | linked_ac_definitions | 1 вместо 0 на валидной записи |

Сильные стороны 11 новых тестов — изоляция Validation, различение unused и used, оба домена, небольшой перебор 4×4, проверка сообщений и побочных эффектов. Матрица проверяет главным образом TaskStore, последний отрицательный CLI-пример использует NOT_ISSUED. Сам по себе отрицательный exit без проверки причины мог бы совпасть с ошибкой inventory. Новые тесты не различают полную definition и похожее начало прозы, произвольное выделение внутри Evidence и реальную границу поля, пересекающиеся диапазоны одной AC. Добавить контрольные пары ниже с единственным достижимым locator, затем повторить с доступным и повреждённым оригиналом.

## Previous Findings Reassessment

| Источник | Итог | Проверка и граница вывода |
|---|---|---|
| IAR1 F001 | PARTIALLY_FIXED → F001 | Обычные full, collapsed, shortcut и definition вне секции распознаются. Пропуск usage на ошибочно классифицированной строке остаётся в новой реализации |
| IAR1 F002 | FIXED | Подпись с кодом и скобкой сохраняется, missing target диагностируется, обе команды evidence различают offline, верный digest, подмену и удаление |
| IAR1 F003 | FIXED | 16 комбинаций, включая GREEN с INCONCLUSIVE, сверены с check_reviews. Для неизвестного verdict предусмотрен отдельный fallback, N/A исключён |
| IAR1 F004 | FIXED | Без указателя отказ, отсутствующий файл отвергнут, локальный файл и anchor приняты, исходный RED остаётся. Содержание опровержения требует чтения человеком |
| IAR1 F005 | FIXED | parse_review и тест complete_requires_structured_or_explicit_none различают нормализованный COMPLETE и неполный импорт. Проверка формы не устанавливает полноту инженерного текста |
| IAR1 F006 | STILL_PRESENT, принятое отложенное наблюдение, ниже | Корректный TODO_001 и независимый REVIEW_001 с [x](missing.md) в Evidence дали tasks show TODO_001 exit 1, только REVIEW_001 missing target |
| IAR1 F007 | FIXED | AGENTS, README и starter/README на снимке указывают P6 и ожидаемую перепроверку, P7 отдельно |
| IAR1 F008 | FIXED | Изолированный Validation и точная мутация выше |
| SR F001 | FIXED в исходных примерах | Проверены literal code, code label и разделённые кодом части псевдоссылки. Общая полнота ограничена F001/F002 |
| SR F002 | FIXED в исходных примерах | Оба new отвергают escape, missing link и local file без расходования 001, допускают offline run. Зависимость от общего discovery сохраняется |
| SR F003 | PARTIALLY_FIXED → F003 | Связанный раздел принят, отсутствующие и реально повторённые ID отвергнуты, совпадающие определения при разных ссылках ошибочно удваиваются |
| SR G01 | Учтено | indirect_invalidation_diagnostic подтверждает WARNING через result.md и отказ прямому новому PASS. Семантика косвенной зависимости остаётся предметом ревизии |
| SR G02 | Исправлено в проверенном случае | compact_evidence_symlink и проверка компонентов до resolve, включая README |
| SR G03 | Частично, см. F001 | Историческая неопределённость сохранена, обычные reference uses найдены, есть регрессия |

**Решение по IAR1 F006.** Перенос оценки на P7 обоснован. TOOLING допускает глобальный отказ, readiness и запись зависят от междоменных связей. Доказано неудобство диагностики, потеря данных или ложная готовность этим сценарием не установлены. На пилоте оценить частоту блокировки адресного чтения, возможность восстановиться по диагностике и объём постороннего контекста. Не считать дефект устранённым или изменение архитектуры уже согласованным.

## Findings

### F001 — Начало строки, похожее на definition, скрывает реальную inline-ссылку

HIGH · VERIFIED · DEFECT · INTRODUCED · блокирует

**Location** — [markdown_support.py](../starter/tools/markdown_support.py), REFERENCE, reference_definitions, link_uses, строки 13–14 и 196–212.

**Governing Contract** — TECHNICAL_CONTRACTS, строки 336–355 и 457–463, явная проверка следует употреблениям обычных ссылок.

**Failure Scenario** — к BODY задачи добавить отдельный раздел Evidence с единственной строкой `[tag]: result.md [log](result.md)`. Хвост с inline-ссылкой не является допустимым заголовком definition. Регулярное выражение принимает префикс, затем исключается вся строка. Контроль — удалить только двоеточие.

**Impact** — реальное ребро исчезает одновременно из discovery и поиска usages. Проверка существования первого пути маскирует ошибку.

**Evidence** — tasks evidence TODO_001 --hash на объекте дал 0, «no declared artifacts», контроль 2, «storage not configured». На 3af573a обе формы дали 2. Прямой Markdown.link_uses на проблемной строке вернул пустой список.

**Acceptance Criteria** — отличать полную definition от префикса прозы, сохранять inline usage. Оба варианта должны дать 2 без mapping и 1 при повреждении. Проверить также разные пути префикса и ссылки, допустимый title и действительно неиспользованную definition без ребра.

### F002 — Жирное выделение внутри Evidence обрывает проверку finding

HIGH · VERIFIED · DEFECT · PRE_EXISTING · блокирует

**Location** — [review_model.py](../starter/tools/review_model.py), finding_labels 116–134, [evidence_support.py](../starter/tools/evidence_support.py), compact_links 123–145.

**Governing Contract** — REVIEW_MANAGEMENT_POLICY задаёт именованные поля, TECHNICAL_CONTRACTS включает ссылки поля Evidence в явный обход.

**Failure Scenario** — в REVIEW_BODY заменить `Actual test.` на тот же текст, пустую строку и `**Run:** [log](result.md)` перед Acceptance Criteria. Контроль — `Run: [log](result.md)`. Парсер finding продолжает поле до известной метки, compact_links завершает его на любой жирной метке с двоеточием.

**Impact** — оформление подписи к эксперименту исключает единственную ссылку из проверки оригиналов.

**Evidence** — reviews evidence REVIEW_001 --hash для жирной подписи дал 0 и «no declared artifacts», для обычной 2 и «storage not configured» на обоих снимках.

**Acceptance Criteria** — одинаковые границы полей в валидации и discovery. Обе формы должны проверять run, следующая настоящая метка должна прекращать обход. Повторить с typed finding и соседним несвязанным finding.

### F003 — Две ссылки на одну строку AC создают ложный дубль

MEDIUM · VERIFIED · DEFECT · INTRODUCED · отдельно не блокирует

**Location** — [task_model.py](../starter/tools/task_model.py), acceptance_criteria 95–124.

**Governing Contract** — TECHNICAL_CONTRACTS 127–138, уникальность определений внутри задачи.

**Failure Scenario** — в BODY при ACCEPTED/IMPLEMENTED заменить локальную AC на `[a](criteria.md) and [b](criteria.md#acceptance-criteria)`. В criteria.md H1 Criteria, H2 Acceptance Criteria и одна строка `- AC-01: ok.`. Без fragment граница начинается на заголовке, с fragment на строку раньше. Ключи seen различны.

**Impact** — index блокирует задачу с единственным определением.

**Evidence** — одна ссылка дала tasks index 0, добавление второй дало 1 с «require unique local AC definitions». Механизм сбора диапазонов введён в 21edb27.

**Acceptance Criteria** — учитывать каждое физическое определение один раз при пересечении диапазонов. Два разных определения одного ID должны по-прежнему давать ошибку, включая разные файлы.

## Assessment

История сохранена. SHA-256 AUDIT_P6.md равен `a4fcc066386cbf10acac425b6fde9e11be46292f0effe8e122a33ab010d45412`. Для распакованного 3af573a повторное хеширование отсортированных LC_ALL=C строк sha256sum с путями ./ дало `ead0804c9d06998f579a82801b6ed09904d07925e8a959815afdcd89c74f73c6`. Между 3af573a и 96273c8 менялись только PROGRESS и VALIDATION. Далее старый SR сохранён, добавлено описание исправлений. Первый Git-снимок самого AUDIT_P6.md — 21edb27. Совпадение с записанным digest не удостоверяет независимо происхождение внешнего файла или наличие Git у первого аудитора.

Повторный проход адресован новому commit, исходный RED сохранён. Исправление не является отзывом finding. После исправлений F001/F002 необходим новый независимый проход на точном снимке с сопоставлением обоих отчётов, отрицательными контролями, полной регрессией и явным решением по F003 и F006 первого прохода. До этого техническую приёмку не подтверждаю.

## Limitations

Нет испытаний на IQScope, измерения реального контекста агента, проверки конкурентной враждебной подмены файлов, всех вариантов Markdown и всех комбинаций импортированных записей. Не подтверждаю внешнюю публикацию объекта по одному локальному Git. Временные пробы изложены для воспроизведения, в штатный набор не добавлены.
