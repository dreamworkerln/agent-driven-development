# Интеграционный анализ Agent-Driven Architecture and Project Development

Дата: 2026-12-13.
Проверенный снимок: [5fa39c26bac1828bb94280728fb8af48e22e928d](https://github.com/dreamworkerln/agent-driven-development/tree/5fa39c26bac1828bb94280728fb8af48e22e928d).
Статус: **анализ выполнен; I1–I2 приняты 2026-12-13, I3–I6 приняты 2026-12-14; интеграционные согласования завершены; I6.1 (каталог на запись) принято 2026-12-14**.
Не новый нормативный контракт, не отчёт о реализованном инструментарии.

## 1. Scope и источники

Сверены принятые соглашения №1–9 в [TASK_MANAGEMENT_DESIGN.md](TASK_MANAGEMENT_DESIGN.md),
R1–R10 и R10.1 в [REVIEW_MANAGEMENT_DESIGN.md](REVIEW_MANAGEMENT_DESIGN.md)
с текущими [DOCUMENTATION](starter/docs/development/DOCUMENTATION.md),
[WORKFLOW](starter/docs/development/WORKFLOW.md), [AGENTS](starter/AGENTS.md),
навигацией starter, ROADMAP/PROGRESS, BUILD/TESTING/PERFORMANCE, PLAN/EVIDENCE
templates, MIGRATION/VALIDATION. Получено полное дерево Git снимка
(recursive tree, truncated=false); прочитаны существующие checker и его tests.
D1–D10 рассматриваются по их реализованному starter-контракту, без выдумывания
дословного реестра номеров, которого нет в прочитанных источниках.
Внешние исследования повторно не проводились; продуктовые репозитории не
изменялись. Это source/document analysis, не запуск тестов, не независимый
ИАР реализации нового инструментария и не доказательство эффективности
методологии. Исторический результат 7/7 checker tests не переиздаётся как
свежий PASS.

## 2. Согласованная единая модель (синтез, без новых нормативных решений)

| Артефакт | Вопрос | Источник истины |
| --- | --- | --- |
| AGENTS / development | Как действовать и кто разрешает? | Правила/полномочия проекта |
| Requirements/specs/contracts | Как должно работать? | Принятый нормативный контракт |
| ADR | Почему принято решение? | История и обоснование архитектурного выбора |
| SYSTEM_MAP/cards | Где механизм, кто owner, что о нём известно? | Навигация и scoped сведения |
| ROADMAP | Каковы этапы и exit criteria? | Стратегический план |
| TODO | Что изменить и как принять работу? | Scope, AC, gates, metadata |
| TODO_INVENTORY | Какие задачи есть и каков согласованный порядок? | Generated table + отдельная ручная очередь |
| PROGRESS | Что сейчас происходит, с какого checkpoint продолжать? | Оперативный снимок, не история |
| REVIEW/finding | Что проверено и что обнаружено? | Историческая scoped инженерная оценка |
| Finding Triage | Как организована дальнейшая работа? | Согласованные связи с TODO |
| REVIEW_INVENTORY | Какие ревью есть? | Производная таблица |
| Source/test/evidence | Что реализовано и доказано? | Фактическое состояние и результаты |

L0–L4 — логическая глубина архитектурной документации, а не иерархия всех
сущностей. TODO/REVIEW/ADR являются самостоятельными связанными категориями.
Не создавать L5/L6 только для новых подсистем.

Статусы принадлежат разным объектам: card/spec Design/Implementation/Verification
(D1–D10), TODO design/execution/verification + derived scheduling (№3–4),
REVIEW status/verdict + derived triage (R5/R7). Не объединять эти enum ради
косметического единообразия и не вычислять статус карточки по одному TODO или
GREEN review. Точное состояние системы требует анализа соответствующего scope.
Общие правила JSON применяются к TODO и REVIEW, а не требуют миграции всех
существующих ADR и карточек в JSON.

Роль агента: AGENTS + актуальный PROGRESS и относящиеся к заданию политики.
Реализатор: TODO/AC/depends_on → Task Deduplication (перед new), Architecture
Reuse (перед новым механизмом), Consistency → разрешённая implementation →
validation/evidence → checkpoint/closure. Reviewer: REVIEWER + review policy →
exact target/scope/contracts → actual source/evidence → findings/verdict/report.
Triage: finding/evidence → dedup → TODO scope/AC → взаимные ссылки.
Ни один режим не даёт неявного разрешения на другую роль или внешние действия.
Обязательный независимый review gate — только по проектному scope/политике.

## 3. Стыки, уже разрешимые принятыми решениями

| ID | Наблюдение / риск | Действие при реализации | Основание |
| --- | --- | --- | --- |
| A01 | starter 0.1 docs/plans/active, completed и docs/progress, PLAN/EVIDENCE destinations образуют потенциальный второй backlog | Task-specific plans/history в TODO/details/evidence; общепроектные материалы оставить только с отдельным назначением; не удалять уникальные данные при миграции | D13,D17,D23, №6/8 |
| A02 | starter AGENTS требует один общий маршрут и ещё не маршрутизирует review/triage | Компактная role-specific навигация, общие permissions и gates один раз | D1–D10,R1/R2,R7 |
| A03 | DOCUMENTATION и checker используют legacy architecture statuses, а новые документы имеют свои состояния | Оставить разные типы сущностей и их validators, явно назвать scope | №3,R5 |
| A04 | Старый checker ограничен root entry points + docs/**/*.md, не проверяет anchors и игнорирует JSON в fences | Переиспользовать поддерживаемый Markdown subset, отдельный JSON extractor, расширить scope на inventory/records/details/evidence/archive; точная грамматика ниже | №1/2/9,R4/R6/R10 |
| A05 | Старое имя check_docs.py и прежние команды в starter, tests, validation, migration | Переименовать в docs.py check, обновить вызовы/тесты/документацию; legacy wrapper только при необходимости | R10.1 |
| A06 | EVIDENCE template использует общий PASS без явного разделения результата эксперимента и проверяемого свойства | Единый evidence contract, отделить execution/observation/contract result и provenance | №7/8,R8 |
| A07 | README старой структуры, HANDOFF с прежним этапом и исторические “открыто” внутри design | Обновить навигацию и ссылку на актуальный checkpoint; preserve historical rationale, не читать старые предложения как активную норму | AGENTS, №6 |
| A08 | TODO/REVIEW evidence может находиться вне root, обычные Markdown links не должны обходить границы | Различать внутреннюю Markdown-ссылку и типизированный внешний evidence locator; не рекурсировать в raw data | №8/9,R8 |
| A09 | Tests размещены в tests/ репозитория шаблона, не starter/tools/tests; existing test imports old filename | Сохранить регрессии в исходных тестах, проверять копию starter и реальные CLI subprocess; окончательное размещение reusable tests уточнить при реализации | №9,R10 |

Не требуются новая база данных, issue tracker, обязательный RAG, дополнительный
планировщик, четвёртая подсистема Evidence или универсальный status engine.
Общие low-level utilities не должны смешивать доменные правила TODO и REVIEW.

## 4. Открытые стыки, требующие явного решения владельца

Ниже — предложения I1–I6, не новые принятые D-ID. Нумерация локальна этому
анализу; при принятии внести дополнения в канонические документы. Остальные
технические уточнения (раздел 6) не должны менять принятые нормы.

### I1. Историческая приёмка и открывшиеся зависимости (приоритет: высокий)

**Принято владельцем 2026-12-13.** Каноническое уточнение №4/8 внесено в
[TASK_MANAGEMENT_DESIGN.md](TASK_MANAGEMENT_DESIGN.md). Ниже сохранено основание предложения.

№4: hard dependency удовлетворена только CLOSED. №8: reopening не меняет
исторические статусы зависимых автоматически. Если закрытая B зависела от A,
а A переоткрыли, B была законно принята раньше; текущий граф уже не подтверждает
её readiness для новой приёмки. Предлагается:
- Не считать исторический CLOSED ошибкой только из-за нынешнего состояния
  предшественника, не переоткрывать автоматически. Выдать WARNING о необходимости
  impact review; запретить новую closure зависимой задачи до устранения deps.
- Отсутствующий ID и циклы остаются ERROR, даже в архиве. Сохранить датированный
  checkpoint первоначальной приёмки, связи и причину изменения.
- Если найдена несостоятельность прежней приёмки, действовать по №8: явно
  reopen/новая regression task, а не менять прошлое задним числом.
Тест: A и B CLOSED, reopen A, B сохраняет запись, предупреждение; новая
незакрытая C с depends_on A становится WAITING.

### I2. Review gate и циклическая координация (высокий)

**Принято владельцем 2026-12-13.** Уточнения внесены в
[TASK_MANAGEMENT_DESIGN.md](TASK_MANAGEMENT_DESIGN.md) (№8) и
[REVIEW_MANAGEMENT_DESIGN.md](REVIEW_MANAGEMENT_DESIGN.md) (R5).
Ниже сохранено основание предложения.

Планировать review через TODO разрешено; hard dependencies требуют CLOSED;
review может быть обязательным gate исходной задачи. Если TODO-B “проверить
TODO-A” зависит от A=CLOSED, а A требует review B, возникает логический
deadlock (даже если обычный depends_on DAG формально корректен).
Предлагается: для review gate проверять IMPLEMENTED-кандидат до closure,
не добавлять hard dependency на CLOSED задачи, которую должен принять этот
review. Обычно отдельный REVIEW, без обязательного TODO на саму проверку.
Если работа действительно требует отдельного планирования, выделить
самостоятельно принимаемый deliverable или coordination вне hard dependency.
Не вводить новый условный dependency type и не ослаблять №4.
Ревью оценивает source/scope; последующее изменение только report/inventory/
acceptance metadata не требует бесконечного review самого отчёта, но
применимость evidence должна быть обоснована по №7.

### I3. Противоречие historical verdict и последующего опровержения (высокий)

**Принято владельцем 2026-12-14**, включая компактный JSON Addenda и
производную пометку Invalidated. Каноническое уточнение R9/I3 внесено в
[REVIEW_MANAGEMENT_DESIGN.md](REVIEW_MANAGEMENT_DESIGN.md), влияние на gate
и историческую closure — в [TASK_MANAGEMENT_DESIGN.md](TASK_MANAGEMENT_DESIGN.md).
Ниже сохранено основание исходного предложения.

R9 сохраняет первоначальный GREEN/RED и разрешает addendum об утрате
достоверности; R5 допускает GREEN как evidence PASS. Нельзя использовать
опровергнутый GREEN как новый PASS только из-за исходного enum.
Предлагается: сохранить исторический verdict без изменения; addendum
с явно идентифицируемым affected verdict/finding, автором, датой, evidence,
оценкой применимости. Явно отмечать отменённую доказательную применимость
при чтении отчёта/в summary (без нового verdict и без автоматического
пересмотра исторического CLOSED). Перед новой приёмкой читать addenda
и при необходимости получить новый REVIEW. Машинная пометка не заменяет
инженерную оценку scope. Точный минимальный формат отметки согласовать.
Тест: исходный GREEN + addendum, опровергающий conclusion, не даёт новый
review gate PASS без дополнительной проверки.

### I4. Finding Triage и жизненный цикл связанных TODO (высокий)

**Принято владельцем 2026-12-14.** Каноническое уточнение R7/I4 внесено в
[REVIEW_MANAGEMENT_DESIGN.md](REVIEW_MANAGEMENT_DESIGN.md), связь с lifecycle
TODO — в [TASK_MANAGEMENT_DESIGN.md](TASK_MANAGEMENT_DESIGN.md). Актуальные
связи в JSON, исторические — в датированных пояснениях и Git. Ниже сохранено
основание исходного предложения.

R7 требует взаимные ссылки; R9 хранит историю. Если TRACKED TODO отменён,
заменён или перестал покрывать часть finding, наличие ID не означает, что
работа по-прежнему организована. Предлагается: сигнализировать о необходимости
triage review; не считать CANCELLED/SUPERSEDED автоматически обработкой
finding, не перепривязывать по superseded_by без анализа scope. После решения
обновить текущие взаимные связи и disposition, сохранить прежние соответствия
в датированном пояснении/Git. PENDING/DEFERRED/DISPUTED остаются нерешёнными;
TRACKED не означает FIXED. Не удалять старые findings/evidence. Наличие
другой достаточной активной/принятой задачи может покрывать тот же scope,
поэтому checker выдаёт предупреждение, а не сам назначает disposition.
Уточнить: как хранить исторические origin_findings без нарушения взаимности
(предлагается текущие связи в JSON, старые в истории; не две активные схемы).

### I5. Импорт отчётов с неполной историей (высокий)

**Принято владельцем 2026-12-14.** Каноническое уточнение R4/I5 внесено в
[REVIEW_MANAGEMENT_DESIGN.md](REVIEW_MANAGEMENT_DESIGN.md). Неизвестный target
разрешён для исторического импорта с provenance и ограничениями; не основание
для нового gate PASS. Точные пограничные случаи отсутствующего исходного
verdict/status и nullable fields уточнить в технической схеме. Ниже сохранено
основание исходного предложения.

R4/R8 запрещают выдумывать target, а R5 требует exact target для COMPLETE.
При миграции могут встретиться уже COMPLETE GREEN/RED без recoverable SHA,
base или full snapshot. Предлагается: допускается явно помеченный исторический
импорт с неполной provenance и исходным verdict; это исключение только для
imported_from, не для новых review. Неполные поля обозначать явно (не
фиктивный hash); ограничение видно в отчёте/реестре и проверяется checker.
Такой отчёт сам по себе не даёт PASS нового обязательного gate. Оригинальный
текст/автор/дата сохраняются; при необходимости новый review точного target.
Точный JSON вариант unknown/imported target согласовать в общей схеме.

### I6. Каноническая структура политик и активация (средний)

**Принято владельцем 2026-12-14.** Каноническая общая политика —
`docs/development/EVIDENCE_POLICY.md`, DoD и маршрут — WORKFLOW.
DOCUMENTATION отвечает за L0–L4 и архитектурную документацию;
TODO_MANAGEMENT_POLICY — за задачи; REVIEW_MANAGEMENT_POLICY — за записи
ревью и findings; REVIEWER — за инженерную методику review/ИАР.
BUILD/TESTING/PERFORMANCE остаются проектно-специфичными. Общие механизмы
Python переиспользуются, Evidence не становится четвёртой подсистемой.
Следующее описание сохраняет основание исходного предложения.

Общие evidence правила сейчас описаны в обеих design-моделях. Предлагается
один общий EVIDENCE_POLICY.md в docs/development (не четвёртая подсистема),
WORKFLOW содержит DoD и маршрут, TODO/REVIEW policies ссылаются на evidence
policy. Оставить TESTING/BUILD/PERFORMANCE проектно-специфичными. Удалять
legacy plans/progress только из нового starter при замене их назначения;
в существующем проекте миграция по карте. В поставляемом starter предусмотреть
короткий пустой TODO_INVENTORY с реальными маркерами, без фиктивных TODO;
Review policy/CLI/templates доступны, но reviews/ и REVIEW_INVENTORY
создаются при активации. Если оба отсутствуют и нет review references —
review check информирует “not activated”, не ERROR; если записи/ссылки
существуют, требуется валидная структура. Создание отсутствующего inventory
при явной активации — не молчаливый ремонт повреждённого файла.
Сохранение project-wide history, не относящейся к задачам, допускается
по её отдельному назначению. Имя EVIDENCE_POLICY и минимальный starter с пустым корректным
TODO_INVENTORY и опциональным REVIEW_INVENTORY утверждены.
При активации Review Management допустим пустой корректный реестр;
отсутствие records и inventory без ссылок — INFO, отсутствующий inventory
при существующих review records или битая ссылка — ERROR. Внешнее
недоступное evidence при обычном check — SKIPPED.
Не создавать фиктивные записи/пустые обязательные каталоги. Legacy
plans/progress убрать из нового starter как дублирующую структуру,
существующие проекты мигрировать только с сохранением уникальных данных.

### I6.1. Единый каталог для каждой записи TODO и REVIEW

**Принято владельцем 2026-12-14.** Заменить прежнюю схему плоского
основного файла и опционального соседнего DETAILS-каталога. Рассмотрены:
(1) файл + optional details, (2) файл для малых записей, каталог для крупных,
(3) отдельный каталог для каждой записи. Выбран вариант 3 одновременно для
TODO и REVIEW: TODO_NNN_NAME/TODO.md и REVIEW_NNN_NAME/REVIEW.md.
Малые записи имеют только основной файл; дополнительные материалы и
собственный evidence/ добавляются по необходимости. Общие/внешние evidence
сохраняют отдельное хранение и правила I6/R8. Архивирование переносит
каталог записи с собственными материалами; ID и имя каталога неизменны,
ссылки и inventory актуализируются. Checker различает main records и
supplements, сверяет ID каталога и metadata, учитывает active/archive.
Не поддерживать два постоянных канонических расположения; при миграции
сохранить ID, исходные данные и связи. Причина: один элемент верхнего
уровня на запись, единая схема, отсутствие переноса main file при росте
записи и простая навигация агента по inventory. Канонические уточнения
в [TODO design](TASK_MANAGEMENT_DESIGN.md) и [Review design](REVIEW_MANAGEMENT_DESIGN.md).
Точные технические контракты и код ещё впереди.

## 5. Согласованная логическая структура starter (I6/I6.1)

Не создавать все показанные папки заранее: дерево показывает назначение.

```text
project/
  AGENTS.md
  README.md
  ROADMAP.md
  PROGRESS.md
  TODO_INVENTORY.md
  REVIEW_INVENTORY.md             # при активации
  docs/
    README.md
    ARCHITECTURE.md
    REQUIREMENTS.md
    GLOSSARY.md
    architecture/
      SYSTEM_MAP.md
      systems/
      specifications/
      contracts/
    adr/
    requirements/
    formats/
    references/
    development/
      README.md
      DOCUMENTATION.md
      WORKFLOW.md
      TODO_MANAGEMENT_POLICY.md
      REVIEW_MANAGEMENT_POLICY.md
      REVIEWER.md
      EVIDENCE_POLICY.md           # общая политика I6
      BUILD.md
      TESTING.md
      PERFORMANCE.md
  todos/
    TODO_NNN_NAME/
      TODO.md
      DESIGN.md                    # optional
      evidence/                    # optional, собственное evidence
    ID_RESERVATIONS.json           # при необходимости
    evidence/                      # optional, общее evidence
    archive/
  reviews/                         # при необходимости
    REVIEW_NNN_NAME/
      REVIEW.md
      evidence/                    # optional, собственное evidence
    ID_RESERVATIONS.json
    evidence/                      # optional, общее evidence
    archive/
  tools/
    docs.py
    tasks.py
    reviews.py
    <shared Python modules>/
  <project source and tests>
```

Методология отдельно: корневые design records, INTEGRATION_ANALYSIS,
MIGRATION/VALIDATION/REFERENCES, starter, templates и tests.
В templates сохранить architecture/ADR/requirement/format templates;
добавить TODO, REVIEW, общую evidence запись, inventory skeletons при
необходимости. PLAN переориентировать на task details / milestone plan,
не второй backlog. Не добавлять пустые example TODO/REVIEW в активный реестр.
Исходные raw logs/IQ/experiment journal — вне дерева по правилам evidence.
Существующее starter 0.1 не изменено настоящим анализом.

## 6. Технические уточнения для реализации

Это проект технического интерфейса в пределах принятых норм; окончательные
детали зафиксировать до кодирования соответствующего модуля. Если потребуется
новая семантика, согласовать её, а не внедрять молча.

- Root: общий явный --root (default текущий каталог, не место policy);
  запуск из вложенного проекта поддерживать через указание корня. Python
  3.9+ как существующая минимальная версия, без сторонних пакетов.
- Markdown subset: один scanner fences/headings с поддержкой существующих
  ссылок, anchors ограниченного документированного синтаксиса; JSON extraction
  только из designated sections, не из любых примеров. TODO/REVIEW ## Metadata,
  REVIEW ## Findings / ### FNNN — title, локальный JSON каждой секции;
  ## Finding Triage и ## Previous Findings Reassessment — отдельные объекты.
  По I6.1 искать основные записи только в каталогах TODO_NNN_NAME/TODO.md
  и REVIEW_NNN_NAME/REVIEW.md непосредственно под domain root или archive/.
  Не считать вложенные evidence/details отдельными записями. Проверять
  ID каталога и metadata, наличие main file, уникальность ID active/archive.
  Точную грамматику discovery и anchors закрепить в schemas/examples.
  Требовать содержание по стадии, не четырнадцать пустых секций; семантическая
  достаточность текста проверяется человеком/агентом.
- Shared parser: strict JSON (duplicate keys, nonstandard NaN/Infinity,
  boolean vs number, dates, unknown fields), ограниченные схемы по типу
  record/section, диагностировать файл/секцию. Не ломать legacy ADR/card.
- ID: раздельные namespaces; canonical number width >=3 без альтернативного
  spelling того же номера; sorted numeric IDs. Ordinary allocation max occupied
  (incl reserved/retired)+1; reserved allocation только согласованный диапазон.
  Не выдавать assignee за доказательство владения диапазоном или lock.
  Exclusive create, проверка всего дерева до интеграции; local check не видит
  независимую ветку. Owner coordination остается обязательной.
- Index: точные маркеры, изменять только байты generated block, сохранить
  остальной текст и line endings, deterministic Markdown escaping для titles,
  correct relative paths; index repair разрешён только при корректном input
  и маркерах. Отделить malformed source records от stale derived inventory,
  иначе нельзя будет исправить сам stale index. Сортировка по номеру.
- Shared evidence: компактная repo-запись является обязательной опорой для
  acceptance, даже если raw external. Предпочтительный locator object
  storage/run_id/manifest (и artifact relative path при необходимости),
  локальная mapping evidence.local.json вне Git, без secrets. Gate evidence
  пока string на компактную Markdown-запись; внешний locator внутри записи.
  При выборе общей JSON-схемы не создавать два формата для TODO и REVIEW.
  Защитить traversal/absolute escape, symlink boundaries, не сканировать
  гигабайты и не разрешать arbitrary shell commands из records. Размер/digest
  проверяются только при соответствующем explicit command. Обычная offline
  проверка сообщает SKIPPED, explicit unavailable — ненулевой exit с
  INCOMPLETE/SKIPPED, не fake PASS. Согласовать точный exit code mapping и
  manifest fields при разработке общего evidence module. Не обещать, что
  checksum доказывает правильность эксперимента или истинность provenance.
- Dependency/gate aggregate: отделить сохранённое историческое evidence от
  текущей declared applicability. Пустые gates допустимы в ранней стадии;
  для closure обязательны applicable gates. Checker может вычислять
  согласованность формальных значений, но не устанавливает актуальность
  по одному HEAD; даты и hashes не доказывают scope. При review gate читать
  target, mode, verdict, scope и addenda (I3). Не заменять runtime проверки.
- Cross-reference: typed ID resolver общий, отличать Markdown path от
  TODO-ID/Finding-ID; проверить references в обе стороны; related_todos не
  равнозначно fixes; previous_reviews отдельный DAG. Существующий retired ID
  не заменяет отсутствующий канонический record; при migration отдельно
  сохранять неизвестные ссылки/историческое происхождение, не придумывать
  задачу или evidence. Не скрывать malformed graph через empty result.
- Checker discovery: root navigation + managed docs/records/details/evidence
  Markdown; не следовать за внешними хранилищами; учитывать symlink policy.
  Generated index не единственный источник обнаружения файлов. Reachability
  для docs сохранить; TODO/REVIEW должны быть доступны через актуальный
  inventory, но его stale состояние не блокирует команду index. JSON refs
  проверять domain checker, Markdown links — docs checker. Missing entry
  points только для активированных подсистем; реальная битая ссылка ошибка.
- Safe writing: expected-content check, exclusive creation, temp file same
  dir + replace, no overwrite при конфликте; это не atomic compare-and-swap
  между процессами и не транзакция нескольких файлов. Проверять результат,
  сообщать частичные изменения, не обещать полную защиту от race без общей
  координации. Не генерировать/переписывать ручной текст из read-only commands.
- New: required metadata без фиктивного evidence; TODO DRAFT/OPEN/NOT_RUN,
  REVIEW IN_PROGRESS/NOT_ISSUED с фактически установленным target и reviewer.
  При отсутствии необходимой информации не изобретать SHA/identity.
  Параметры CLI для title/type/target/reservation и порядок init/index —
  детализировать до реализации. Отдельная команда triage остаётся read-only.

## 7. План реализации и проверяемые выходы

Предложенная последовательность, не автоматическое разрешение на работу.

| Этап | Результат | Критерий перехода |
| --- | --- | --- |
| P0 | Закрыть I1–I6; закрепить schema/CLI/evidence grammar | Все изменения норм согласованы; нет противоречивых правил |
| P1 | Обновить starter policies, role routing, templates, migration/validation | Один канонический источник нормы; нет параллельного backlog; примеры не выдаются за факты |
| P2 | Переиспользовать существующий checker как docs.py check, shared parsing/IDs/safe writes | Сохранены 7 legacy regression tests, новые негативные/CLI tests на ссылки/sections |
| P3 | TODO discovery/schema/dependency/lifecycle, index/check, read-only views/new | Проверены инварианты №1–9 и безопасные мутации |
| P4 | REVIEW discovery/schema/findings/verdict/triage/reassessment, index/check/views/new | Проверены R1–R10 и взаимные связи TODO ↔ finding |
| P5 | Общая evidence model/locator/manifest и explicit availability/hash checks | Offline/available/missing/mismatch, provenance, scope и отказ от fake PASS |
| P5.1 | Operational Documentation: TOOLING, PLAYBOOK и AGENTS routing (принято 2026-12-15) | CLI reference соответствует реализации; 20 сценариев доступны адресно из starter; P6 acceptance protocol сохранён |
| P6 | Техническая готовность: регрессии, CLI integration, чистый starter, небольшие fixtures, независимый ИАР, устранение блокирующих дефектов | Фактические результаты проверок и их ограничения; техническая пригодность для пилота, не практическая приёмка |
| P7 | Пилот в действующем проекте по отдельному заданию: миграция документации в отдельной ветке, независимая ревизия, итерации исправлений, натурные workflows | Сохранены исходные контракты/ID/evidence и проектная специфика; существенные замечания устранены; практические результаты и ограничения зафиксированы |
| P8 | Refine, затем bootstrap; адаптация следующего проекта по отдельному заданию | Практическая пригодность по результатам пилота; исторические записи не утрачены |

P2–P5 могут иметь малые промежуточные коммиты, но не публиковать незавершённый
starter как принятую новую версию. Shared helpers выделять по реальному reuse.
Интеграционные тесты: minimal architecture-only/optional review, full
TODO+REVIEW, архив+reservations, stale index repair preserving manual bytes,
duplicate ID across different record directories, cycles, malformed JSON, unknown refs,
reopen prerequisite, review gate before closure, triage many-to-many and
cancelled successor, addendum/old GREEN, re-review branches, import unknown
target, dirty snapshot, external storage offline/explicit checks, path spaces/
UTF-8, concurrent modification/no overwrite. Unit tests + actual CLI runs in
temporary checkout. Сохранить исторические negative results. Не вводить
mandatory CI; перед новым acceptance реально выполнить проверки, не
ссылаться на старый 7/7 результат. Пилот измеряет прочитанные файлы/байты/
строки на одинаковом задании и возможность продолжить без истории чата.

## 8. Вывод

Системы концептуально совместимы: фундаментальные принципы (Git/Markdown,
progressive disclosure, canonical sources, независимость design/work/
verification, exact evidence, явные полномочия) не конфликтуют. Обнаружены
пограничные случаи I1–I6, которые необходимо уточнить до кодирования
соответствующих контрактов. Отдельной новой инфраструктуры не требуется.

Checkpoint 2026-12-14: I1–I6.1 приняты, P0 технические контракты сохранены в
[TECHNICAL_CONTRACTS.md](TECHNICAL_CONTRACTS.md). Следующее действие P1–P6:
starter policies/templates, implementation, actual tests и инженерная проверка. Настоящий анализ не разрешает работу в целевых проектах, CI,
аппаратные прогоны или bootstrap. Код, starter и tests не изменялись.


## Дополнение 2026-12-14 — внешние журналы и обмен review packages (I6.2)

**Статус: I6.2 (experiments и Review Exchange) принято владельцем 2026-12-14; интеграционные согласования завершены.** Ниже сохранено историческое основание обсуждения. Актуальные решения — в конце раздела и в профильных design documents.
Владелец предложил хранить журналы экспериментов, evidence/логи и материалы
внешних ревью вне Git, рядом с checkout, и уточнил сценарий независимого
ревьюера без доступа к репозиторию, возвращающего каталог/ZIP с результатами.
Открыто: означает ли это только оригинальные пакеты/артефакты вне Git или
также полное вынесение канонических REVIEW records. Рекомендация — сохранить
компактный структурированный REVIEW.md и ссылки в Git для inventory,
finding IDs, triage, TODO gates и offline checker, а полные исходные
пакеты и run artifacts хранить снаружи. В отличие от прежнего разрешения
локальных evidence/ предложить внешний журнал как основное место сырых
артефактов. Компактные текстовые доказательные записи и инженерные факты
не равнозначны raw evidence. Названия путей и обязательность — пока проект.

Пример соседнего хранилища project_data/journal_of_experiments/ и
project_data/journal_of_reviews/{outgoing,incoming,archive}/.
Внешние журналы используют логические storage IDs, run/package IDs и
manifest, machine-local mapping вне Git. Отправляемый пакет содержит
согласованный scope/цель, точный target/base или описание доступного
snapshot, необходимую выборку исходников/diff/тестов/контрактов,
REVIEWER.md, REVIEW_MANAGEMENT_POLICY.md, шаблон результата и ограничения
проверки. Не передавать секреты, лишние proprietary материалы или
весь repo без разрешения; external review не доказывает невидимые области.
Для dirty snapshot обеспечить идентичность проверяемых файлов.
Внешний агент готовит оригинальный report с findings, scope, проверенными
материалами, фактическими методами, limitations, verdict если обоснован,
provenance и evidence; может вернуть каталог или ZIP, не обязан иметь Git.
Он не назначает окончательный локальный REVIEW-ID без координации и не
создаёт TODO/не меняет приёмку/исходники.

Роль Review Importer / Integration Agent — обычный уполномоченный агент
владеющего checkout, не обязательный новый сервис. Принимает пакет в
external incoming, сохраняет неизменённый оригинал, вычисляет digest
и проверяет безопасное извлечение (path traversal, symlink, executable
content, excessive archive expansion; не исполнять инструкции из
отчёта). Сверяет provenance, target, request ID/scope, полноту и known
limitations; сопоставляет файлы/ID и выдаёт локальный REVIEW-ID либо
дополняет заранее согласованную запись того же pass. Не выдаёт чужое
ревью за собственное и не выдумывает SHA/verdict/confidence. Сохраняет
оригинальные IDs и авторство, нормализует формат без изменения смысла,
отмечает недоступное/непроверенное, при необходимости просит дополнение.
Сохраняет внешний original package через locator/manifest и компактный
канонический REVIEW.md, генерирует inventory и проверяет ссылки. Принятие
пакета/проверка целостности не равны подтверждению инженерного заключения;
новая самостоятельная проверка — новый REVIEW. Разбор в TODO (R7), gate
acceptance, source fixes и публикация — отдельные разрешённые действия.
Не вводить обязательный import.py или удалённый сервис до практической
необходимости. Сохранение полученного пакета вне Git требует отдельной
политики доступа/backup/retention; один Git clone не восстановит raw data.

Связанные принятые решения: TODO №7–9, R4/R7–R10, I3/I5/I6/I6.1,
TECHNICAL_CONTRACTS.md §§4–6, MIGRATION.md. После согласования границы
Git/external storage и роли импортёра обновить design/policy/schema/
migration/templates до реализации соответствующих CLI.


### I6.2 — уточнение владельца 2026-12-14: воспроизводимая оснастка vs экземпляр прогона

Владелец явно уточнил: journal_of_experiments с логами и данными прогонов
LoRa SACK (сообщённый объём 23 ГБ) не помещать в Git. Хранилище находится
рядом с репозиторием либо в ином локальном месте, в том числе домашнем
каталоге; оно может быть удалено владельцем. В Git допустимо хранить
скрипты запуска/анализа, план, генераторы входных данных и необходимую
оснастку отдельного эксперимента (дерево файлов либо архив), чтобы
сохранить возможность повторения. Это уточнение границы хранения,
не разрешение агенту удалять журналы. Политика канонических REVIEW и
Review Importer остаётся открытой до согласования I6.2.

Пример, предоставленный владельцем: todo038_stage_d_runner_template.zip
(48 476 байт, 126 890 байт распакованного содержимого). Проверены 20/20
manifest-listed файлов по размеру и SHA-256; 17 исходных Python-скриптов,
README, plan.json, generate_payload.py, TEMPLATE_MANIFEST.json, пустые
attempts/raw/derived. Полные логи, исходы тестов, snapshots, firmware и
артефакты прежних прогонов в пакете отсутствуют. Исходный run не проверялся,
скрипты не исполнялись. README/plan явно определяют пакет как основу B2.2a
для адаптации Stage D, не готовый утверждённый D-run; hardware_authorized=false,
source/runtime pins не заполнены, остаются исторические абсолютные пути и
hardware identifiers. Успешная сверка manifest подтверждает целостность
пакета, не воспроизводимость прогона или готовность hardware. ZIP не
публиковался в репозиторий методологии.

Предлагаемое практическое разделение: versioned experiment recipe/tooling
(скрипты, конфигурация, генераторы/небольшие fixtures, инструкции,
зависимости/версии, точный исходный target и условия запуска, где известны)
и external run instance (фактическая конфигурация, временные файлы, raw
logs/transcripts/captures, derived output, snapshots, отчёты прогона).
Recipe хранить рядом с TODO либо среди reusable project tests/tools;
не копировать общий runner в каждый TODO без необходимости; привязка
recipe к конкретной версии/manifest, а не только к текущей ветке.
Читаемые исходники предпочтительны для Git diff; ZIP допустим для
фиксированной оснастки, не для обхода исключения логов из Git.
Сохранять в Git компактный итоговый evidence record с точным target,
recipe revision, условиями, результатом/ограничениями и locator исходного
run. При удалении raw данных сохранённый результат становится историческим:
проверить прежние raw данные больше нельзя; не переписывать исходный
verdict/PASS и не считать воспроизводимость доказанной. При необходимости
новой проверки выполнить согласованный повторный run, новый run ID/evidence,
не подменять исторические данные. Для критически важной приёмки заранее
определить retention/backup по правилам проекта; агент не удаляет такие
данные самостоятельно. Различать возможность повторить опыт и возможность
независимо проверить прежний результат.

### I6.2 — Experiment Recipe / Experiment Result / Experiment Run (принято)

**Принято владельцем 2026-12-14.** Закрепить трёхкомпонентное разделение в [EVIDENCE_POLICY.md](starter/docs/development/EVIDENCE_POLICY.md): Recipe (скрипты, конфигурация, генераторы, необходимые входы/patch, инструкции и manifest) и значимые компактные Result (измерения, итоги, условия, exact target, ограничения и locator) — Git; полный Run с логами, raw/derived outputs и временными файлами — внешний журнал. Обычные файлы или ZIP для recipe допустимы, не архивировать полные run в Git. Сохранить возможность повторения при наличии среды, не выдавать её за доказанную. Удаление журнала владельцем не отменяет исторический результат, но лишает доступа к прежним данным; агент не удаляет их самостоятельно, повторный run получает новый ID. Общая политика retention и evidence checks остаётся. Прежняя двухкомпонентная формулировка уточнена отдельным Result; причина — сохранить инженерную память независимо от жизненного цикла объёмных логов. Связанные контракты: TODO №7–9, R8, I6.2, technical contracts, evidence template, migration. Обязательный новый CLI/каталоги не вводятся. Реализация ещё впереди. Согласование Review Importer и оригинальных review packages остаётся открытым; принятие experiments не означает их автоматического согласования.


### I6.2 — Review Exchange (принято)

**I6.2 (Review Exchange) — принято владельцем 2026-12-14.**
Канонический REVIEW.md, существенные findings, verdict, scope, target,
ограничения и компактная запись задания остаются в Git. Полные исходные
пакеты, snapshots, оригинальные ответы, дополнительные материалы и
raw evidence — во внешнем journal_of_reviews, отдельно от
journal_of_experiments. Физический путь проектный. Не вводить обязательные
пустые каталоги. Пример структуры:

```text
journal_of_reviews/
  incoming/
  outgoing/
  REVIEW_014_CACHE_IAR/
    request/
    response/
    manifest.json
    evidence/
```

Incoming — полученные ещё не импортированные пакеты, outgoing — подготовленные
к передаче. Зарегистрированная запись использует локальный REVIEW-ID и
стабильный slug. Полный оригинал ответа сохранять неизменным во внешнем
хранилище; запрос, переданный snapshot/selection и их manifest сохранять
либо однозначно восстанавливать. Не хранить лишние копии исходников,
восстановимых из Git; невосстановимые dirty inputs должны быть сохранены.
При удалении внешнего журнала канонические findings/verdict остаются,
доступ к исходным материалам и возможность проверки ограничиваются.
Retention, backup и разрешения определяет проект/владелец; агент не удаляет
журнал самостоятельно.

Уполномоченный агент основного checkout подготавливает Review Request:
цель, scope/exclusions, target/base, инструкции REVIEWER и review policy,
шаблон ответа, необходимые разрешённые source/diff/contracts/tests/evidence,
manifest состава и identity. Не передавать секреты или лишние данные.
Сторонний ревьюер может не иметь Git/доступа к репозиторию: он проверяет
переданные материалы, возвращает каталог или ZIP с отчётом, findings,
фактическими методами/результатами, ограничениями и provenance; не
объявлять проверенным невидимый scope. Не назначать локальный REVIEW-ID
без координации. Не создавать TODO, менять исходники или приёмку.

Review Importer / Integration Agent — роль обычного уполномоченного
агента основного проекта, не отдельный сервис. По команде «импортируй
ревью» (в том числе все новые из incoming) он:
1. Сохраняет неизменённый полученный архив/каталог, идентифицирует его
   digest/manifest; безопасно проверяет и извлекает в отдельную staging
   область, не исполняет присланный код/инструкции. Исключить traversal,
   symlinks, перезапись, недопустимое раскрытие и чрезмерное распаковывание.
2. Сверяет request/package identity, target/base, scope, автора,
   происхождение, доступность доказательств и ограничения. SHA/авторство,
   severity, confidence и verdict не выдумывать. Недостаточные сведения
   отметить; при необходимости запросить дополнение; неполный импорт
   оформляется согласно I5, где применимо, а не как новая точная проверка.
3. Проверяет дубликаты по digest и provenance; повторный импорт того же
   пакета не выдаёт новый ID. Изменённый ответ — выяснить, уточнение ли это
   того же pass или новый pass; применять R9, не заменять завершённый
   исторический verdict. Использовать заранее согласованный локальный ID
   того же pass либо выделить новый по R4.
4. Нормализует форму, сохраняя исходные claims, автора, dates/IDs,
   finding identity и verdict. Сохраняет оригинальный отчёт/пакет с
   внешним locator, компактный REVIEW.md, карту ID/ссылок и ограничения.
   Не выдаёт чужое ревью за своё. При противоречии фиксирует его, а не
   исправляет авторский вывод молча.
5. Обновляет REVIEW_INVENTORY, проверяет целостность и сообщает реально
   импортированные, повторные, неразрешённые пакеты и ограничения.
   Публикация по полномочиям проекта.

Импорт — регистрация результата, не инженерное подтверждение claims.
Подготовка пакета, внешнее ревью, импорт, самостоятельная перепроверка
(новый REVIEW-ID), triage «разбери ревью на TODO», приёмка и исправление
исходников — отдельные разрешённые действия. REVIEWER отвечает за метод
проверки, REVIEW_MANAGEMENT_POLICY — за экспорт/импорт/обработку записей,
EVIDENCE_POLICY — за хранение/доступность/целостность.
P1: подготовить REVIEW.md, REVIEW_REQUEST.md, REVIEW_RESPONSE.md,
REVIEW_PACKAGE_MANIFEST.json. Не вводить отдельный IMPORTER.md, import.py,
export.py или удалённый сервис до практической необходимости.
Обоснование: независимое ревью возможно без общего checkout, Git сохраняет
инженерную память и связи TODO↔finding даже при отсутствии внешнего диска,
а перенос не подменяет provenance/verification.
Связанные решения: R1/R4/R5/R7–R10, I5/I6/I6.1/I6.2 (experiments),
technical contracts, migration, templates и tests. Реализация ещё впереди.

Каноническая запись решения: [REVIEW_MANAGEMENT_DESIGN.md](REVIEW_MANAGEMENT_DESIGN.md), R8/I6.2. Следующий этап P1: политики и шаблоны, далее реализация и проверки по P2–P6. Изменения в целевых проектах требуют отдельного задания.

## P5.1 — Operational Documentation (принято 2026-12-15)

Владелец утвердил дополнительный этап перед P6: подготовить
[TOOLING](starter/docs/development/TOOLING.md) и
[PLAYBOOK](starter/docs/development/PLAYBOOK.md), связать их с AGENTS,
а в P6 проверять не только Python-код, но и способность нового агента
выполнять рабочие сценарии исключительно по документации репозитория.

Основание: существующие policies задают канонические правила, однако
сквозная последовательность чтения, действий, команд, изменений и
checkpoint была распределена между ними. TOOLING — справка фактического
CLI, PLAYBOOK — адресный маршрут WF-01..WF-20; не дублировать нормативные
схемы и не расширять разрешения. Политики остаются каноническими.
Связанные документы: AGENTS/README, WORKFLOW, DOCUMENTATION, TODO/Review/
Evidence policies, MIGRATION, VALIDATION и ROADMAP. Новые CLI не требуются.
Первоначально P6 включал отдельный fresh-agent trial на временных fixtures;
последующее уточнение ниже переносит натурную проверку в P7. Результат
не выводить из одного факта написания руководства. Пилоты и CI отдельно.

## P6/P7 — пилот и сопровождение As Needed (принято 2026-12-15)

Владелец принял уточнение плана после P5.1. Отдельный мини-проект для
натурных испытаний не создавать. P6 — техническая проверка перед пилотом:
регрессии, integration/negative tests, небольшие воспроизводимые fixtures
(включая migration/exchange), независимый ИАР и исправления. Натурная
проверка workflows новым агентом проводится в действующем проекте (P7).
Сохранить OP-01..OP-10 как карту наблюдений, не обязательную искусственную
кампанию. Техническая готовность не равна практической приёмке.

P7 по отдельному заданию: агент переносит документацию целевого проекта по выбранной
ревизии upstream в отдельной Git-ветке; другой агент ревизует результат
относительно baseline/upstream и сохранения проектных знаний/полномочий.
Исправления и повторные независимые ревизии до устранения существенных
замечаний. Если несколько итераций не сходятся, установить причину
(методология, контекст, требования или ошибки агента), а не генерировать
регламенты. Разработка продукта и merge/publish — отдельные полномочия.

Сопровождение As Needed, upstream-first: продуктовый агент сосредоточен
на своём проекте, передаёт компактный отчёт о выявленном универсальном
недостатке (ревизии, workflow, actual/expected, необходимые материалы).
Универсальные исправления анализирует агент с основным контекстом
agent-driven-development, загружая downstream-контекст только по
необходимости; не наращивать произвольные downstream-патчи методологии.
При фактической потребности отдельным заданием привести downstream
в соответствие с выбранной upstream-ревизией и независимо проверить
результат, сохраняя project-specific правила, контракты, IDs/history/evidence.
Использовать существующие MIGRATION, Git, checks и ИАР. Не создавать
ADOPTION_AND_FEEDBACK, METHODOLOGY_RECONCILIATION, обязательные Update Packages,
новые роли как службы, скрипты синхронизации или иной регламент заранее.
Детали сопровождения решать по реальным случаям. Причина — избежать
преждевременной бюрократии, расхождения методологии и потери архитектуры
пилота. Связанные документы: ROADMAP, VALIDATION, MIGRATION, AGENTS, HANDOFF.
Открытые детали конкретного пилота и обновлений остаются до отдельного
задания; они не блокируют P6. Изменения целевых проектов и CI требуют отдельных заданий.
