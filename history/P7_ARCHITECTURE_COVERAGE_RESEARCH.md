# P7 — исследование архитектурного покрытия и трассировки ADR/TODO

Дата: 2026-12-16. Статус: **исследование; варианты предложены, новые нормы не приняты**.
Разрешение владельца: изучить действующие нормы и предложения downstream-ревьюера,
не реализовывать новый checker и не считать предложенное решение единственным.
P7 открыт; продуктовые работы IQScope приостановлены.

## Исходные данные и границы

Upstream/dev `0b58858fd9b898d8deaff81c9388890c10bd658e`; IQScope/dev
`fb390bf544f589a1a46cee767cd7fe30fe1b7eb2` (локальная README-правка;
родитель `ca21a6352dadc23e2c7a690bfccb370bb127f44c` — приёмка TODO_001).
Downstream-ревью по предоставленному владельцем отчёту на `a30476f`:
из шести записей карты только две имеют отдельные L2-карточки, отсутствует
Scope в обеих; SIDECAR отсутствует в L3-индексе; ResourceBudget status был
устаревшим на момент ревью. Сверка текущих Markdown подтверждает 2/6 отдельных
карточек, отсутствие Scope и пропуск Sidecar. Две отдельные карточки не
означают автоматически лишь два логических L2: обзор может жить в спецификации.
ResourceBudget status уже обновлён после ревью (TODO_001 закрыт; Partial всей
подсистемы сохраняется). Новый полный аудит исходников или CI не выполнялся.

## Нормативная сверка

- [DOCUMENTATION](../starter/docs/development/DOCUMENTATION.md), Progressive
  disclosure: L0–L4 — логические представления, не обязательные отдельные
  файлы/директории. L2 допустим как обзор спецификации. ADR, TODO, REVIEW —
  самостоятельные связанные категории. Independent statuses: applicable Scope
  и три независимые оси, verification относится к версии/окружению/scope.
  Maintenance требует синхронизировать affected specs/contracts, map/card,
  requirements, ADR при изменении решения, tests и status/evidence в том же
  изменении, индексировать новые документы. Нет формального определения
  полного множества самостоятельных mechanisms и точного покрытия L1/L2.
- [SYSTEM_MAP](../starter/docs/architecture/SYSTEM_MAP.md) и [L2 index](../starter/docs/architecture/systems/README.md):
  owner/boundary, card or specification, implementation/verification, aliases,
  поиск в исходниках при отсутствии записи; не перечислять все классы.
  [SYSTEM_CARD template](../templates/SYSTEM_CARD.md): Scope, Design,
  Implementation, Verification, Evidence, purpose/capabilities, owner/boundaries,
  reuse/extension, links to contracts/requirements/ADR/source/tests/evidence.
  Нормативные поля и физическое оформление шаблона следует различать.
- [WORKFLOW](../starter/docs/development/WORKFLOW.md), Reuse Before Invention,
  Consistency Gate, Task lifecycle и Definition of Done: проверка owner,
  scope/AC/contracts, поиск в коде/тестах, обновление map/card, docs sync перед
  closure. [PLAYBOOK](../starter/docs/development/PLAYBOOK.md) WF-03/04/06/07/08:
  при проектировании обновить map/связанный TODO, не считать Accepted
  разрешением реализовывать; перед закрытием проверить scope/AC/gates/docs sync.
  Нет явного результата проверки двунаправленного архитектурного покрытия.
- [REVIEWER](../starter/docs/development/REVIEWER.md) и WF-10/11: контракт,
  ownership, production source, BASE..TARGET, tests, evidence, coverage/limits;
  нет отдельной обязательной строки architecture coverage code -> owner -> map.
- [MIGRATION](../MIGRATION.md): coverage старых существенных записей при
  миграции и практическая навигация, не универсальная проверка нового кода.
- [TODO policy](../starter/docs/development/TODO_MANAGEMENT_POLICY.md), Body
  and lifecycle и Closure: actual contracts/requirements в scope; [TODO template](../templates/TODO.md)
  предполагает requirements/spec/ADR links. Обязательной формальной связи
  TODO<->ADR нет. [ADR template](../templates/ADR.md) содержит context,
  alternatives, decision, rationale, consequences, related requirements/specs,
  verification, supersession; обязательного origin TODO/implementation TODO нет.

## Фактический checker

[docs.py](../starter/tools/docs.py) ENTRY_FILES: AGENTS, ROADMAP, PROGRESS,
docs/README, ARCHITECTURE, SYSTEM_MAP; optional README/TODO_INVENTORY/
REVIEW_INVENTORY. Reachability обходится из объединения точек входа, не только
из L0 (inspect, строки 146–157). Все существующие docs/*.md должны быть
достижимы, TODO/REVIEW обнаруживаются отдельно. Проверяются existing links,
поддерживаемые anchors, ADR ID/status/replacement. В systems/specifications/
contracts (кроме README) проверяются ровно три оси статуса (строки 141–145),
но не Scope, owner, evidence, map row schema, вид целевой ссылки или полнота
индексов. Реализация намеренно не анализирует source semantics; технический
контракт сохраняет reachability из entry points, не требует L0-only.
[TOOLING](../starter/docs/development/TOOLING.md): ERROR formal violation,
WARNING meaningful limitation/history, SKIPPED incomplete; exit 0 не приёмка.

Контрольные эксперименты 2026-12-16: отдельные независимые временные копии
`git archive HEAD` IQScope на указанной ревизии, Python `tools/docs.py check`.
В upstream и IQScope `docs.py` совпадает байтово (cmp). В рабочих деревьях
мутаций нет. Синтетический .cpp не добавлялся в сборку: эксперимент показывает
нечувствительность к наличию файла, а не реально внедрённую функцию.

| Изменение относительно baseline | Exit | errors | warnings |
| --- | ---: | ---: | ---: |
| Без изменения, 102 Markdown | 0 | 0 | 0 |
| Строка ExampleOwner в Existing mechanisms без ссылок/карточки плюс синтетический .cpp | 0 | 0 | 0 |
| Только новый .cpp без записи в карте | 0 | 0 | 0 |
| Удалён SPECTRAL.md, входящие ссылки сохранены | 1 | 3 | 0 |
| Новый валидный по трём статусам EXAMPLE.md без ссылок на него | 1 | 1 | 0 |
| AGENTS.md заменён на заголовок и текст без ссылок | 0 | 0 | 0 |
| SPECTRAL.md оставлены только заголовок и три статуса | 0 | 0 | 0 |

Во всех экспериментах skipped=0. Ошибки controls — missing target (три ссылки)
и unreachable documentation соответственно. Исследование не является regression
suite, ИАР, доказательством реального code coverage или разрешением менять CLI.

## Варианты, не утверждённые

Цель — не количество файлов, а поиск архитектурного владельца/контракта и
проверяемость текущего поведения без чтения всего репозитория. Самостоятельный
механизм — кандидат на отдельную запись, если имеет самостоятельный контракт,
владение состоянием/ресурсом, жизненный цикл, capability/reuse или значимую
границу ответственности. Признаки не означают «один класс = одна карточка»;
локальные части могут быть явно охвачены карточкой владельца. QtLogBridge и
RecordingMetadataStore — примеры для обсуждения, не новые нормативные границы.

1. Процесс без нового checker: до реализации определить affected/new owner,
   обновить карту Planned при принятом дизайне; L2 обзор/контракт; в том же
   изменении синхронизировать L1–L4; в DoD зафиксировать проверку scope и обратного
   покрытия diff; при переносе/удалении обновить владельца/статус и маршруты.
   Минимальная сложность, но зависит от агента и review.
2. Формальный контракт строки карты: явные роли ссылок L2/L3/L4 source/test/
   evidence, stable mechanism ID (если нужен), проверка существования,
   scope/status/applicability. Markdown-таблица может остаться единственным
   каноническим реестром. Не привязываться к русскому заголовку или имени
   конкретного файла, допускать shared contracts, embedded L2, staged/partial
   states и обоснованный N/A. Не требовать отдельного evidence от Planned.
   Детали структуры, error policy и migration ещё требуют согласования.
3. Типизированный registry/manifest + производный SYSTEM_MAP: более надёжный
   парсинг/роль ссылок, возможность inverse index; цена — tooling, миграция и
   риск двух канонических источников. Не вводить без доказанной необходимости.
4. Coverage code -> owner по изменённым файлам: обязательная инженерная сверка
   для нового/изменённого механизма; явное решение new/reuse/extend/none с
   обоснованием и route. Автоматический сопоставитель directories/build targets
   может давать подсказки, но не определяет архитектурную сущность и не заменяет
   ревью. Для полного аудита — проверка инвентаризации, не только diff.

Предлагаемый компромисс для обсуждения: сначала вариант 1 и проверка на реальных
сценариях P7, затем минимальный вариант 2 для объективных нарушений. Не вводить
отдельную подсистему/формат заранее. Не превращать каждый TODO в новый ADR;
принятый ADR сам по себе не разрешает работу. Planned -> Partial -> Implemented
отдельно от Design/Verification и статусов TODO. Для partial сохранять фактический
scope и missing tests/evidence; не создавать фиктивные ссылки/результаты.

### Диагностика (кандидат)

ERROR: нарушение согласованной формальной обязательной структуры (missing
required L2/role link, missing Scope в применимой карточке, broken links,
невалидные статусы). WARNING: старый согласованный migration gap с явным
scope/долгом, подозрение на статус/owner mismatch или неполное покрытие,
которое checker не может доказать. SKIPPED: реально невозможная обязательная
проверка, не PASS. Semantic finding: незарегистрированный механизм или неверная
граница/контракт — human/agent review, blocker если затрагивает AC/DoD. Не
понижать подтверждённый новый дефект до WARNING ради зелёного CI; severity
checker не равна review verdict. Не вводить blanket legacy exception.

### ADR и TODO — независимые оси, отношения многие-ко-многим

Предложение downstream: из TODO видеть архитектурные основания, из ADR —
происхождение и задачи реализации. Польза — traceability при смене агента,
поиске закрытых задач и анализе supersession/impact. Риски — дублирование,
необоснованная обязательность ADR для простых fixes, редактирование Accepted
ADR как журнала, путаница origin vs implements vs verification. Многие
архитектурные решения приняты раньше TODO; происхождение может быть unknown
или external/history, не изобретать фиктивный origin.

Варианты: A — прямые Markdown links в Scope TODO и явный origin/related tasks
в ADR, с ручной синхронизацией; B — TODO хранит типизированные applicable ADR
relations (например implements / affected-by / proposes-change; названия не
согласованы), ADR хранит историческое происхождение при наличии, обратный
список строится поиском/производным индексом по active+archive TODO; C —
отдельная relation registry (пока избыточно). При A двусторонняя запись
обеспечивает навигацию, но требует reciprocal check; при B одна каноническая
сторона не создаёт дублирующих списков. Для ADR origin и реализация — разные
отношения; одна задача может реализовать часть нескольких ADR, один ADR —
много задач; отдельные ADR для каждого TODO не требуются. Normative ADR
content не менять молча; traceability metadata не должна менять решение/статус.
Не применять TODO dependency/closure gates к ADR references; ссылка не доказывает
implementation или verification, а архивный TODO не исчезает из поиска.

## Открытые решения владельца

1. Определение самостоятельного механизма и достаточного L2 (включая embedded).
2. Lifecycle: когда нужна Planned запись, какой маршрут и какие ссылки для
   Planned/Partial/Implemented; какой observable результат architectural DoD.
3. Нужна ли строгая rooted reachability из AGENTS или достаточны согласованные
   entry points плюс обязательный AGENTS -> SYSTEM_MAP route; индексная полнота
   отличается от reachability. Учесть независимые managed records и history.
4. Минимальный формальный контракт карты, scope/evidence fields, legacy policy
   и ERROR/WARNING/SKIPPED; выбрать формат только после норм.
5. ADR/TODO traceability: виды отношений, canonical direction, обязательность
   по применимости, исторические origin и archive, ручная/производная обратная
   навигация. Не менять metadata schema без согласования.
6. После принятия норм — критерии регрессий (missing row link, missing target,
   embedded L2, unindexed but reachable, Planned, partial, valid shared owner,
   independent TODO/ADR history, reverse coverage in scoped review). Отдельно
   согласовать implementation и IQScope remediation, затем независимый аудит P7.

Нормативные файлы starter, шаблоны, исходники checker, настройки CI и IQScope
не изменены в этом исследовании. Полный suite не запускался.
