# P7 — аудит доступности нормативных правил и workflow

Дата: 2026-12-16. По заданию владельца после принятия ACOV-03. Это исследование
и SELF_REVIEW документационного маршрута, не независимый ИАР, не новая норма
и не решение о закрытии P7. Нормативные политики, starter, шаблоны, checker,
пилотный проект и CI в этом проходе не изменялись.

## Область и метод

- Upstream `dev`, `e3ff74700e328e0d108fa9ba7aacc4277604d020` (ACOV-03 принят,
  изменения относительно предыдущей ревизии только в design/PROGRESS).
- IQScope `dev`, `c179909de9d44a0a9c343f08fc83c7d9c498594e`, получен штатным
  GDI pull в отдельный checkout, publication
  `b6c35d6c51b8d6c762070a74c779016b28e97dd319d6d0f082d82d7ae2552fd1`.
  Рабочий IQScope `fb390bf544f589a1a46cee767cd7fe30fe1b7eb2` содержит
  неопубликованный отдельный коммит README и не перезаписывался; ветки
  разошлись после `ca21a63`. Объединение не входило в задание.
- Прочитаны L0, индекс документации, весь PLAYBOOK, WORKFLOW, DOCUMENTATION,
  TODO/REVIEW/EVIDENCE policies, REVIEWER, TOOLING, BUILD/TESTING/PERFORMANCE;
  в IQScope сопоставлены общие документы, проектные правила, маршруты
  сборки/CI/тестирования/профилирования, карта и карточки. Проверка содержания
  касается нормативного routing и полноты основных процессов, а не аудита
  каждого инженерного контракта, source/test или внешнего журнала.
- Запущены `python3 tools/docs.py check`, `python3 tools/tasks.py check`,
  `python3 tools/reviews.py check` из starter и отдельного IQScope checkout.
- Дополнительный read-only обход Markdown-графа: единственный корень AGENTS.md,
  Markdown.link_uses() + local_link() из текущего markdown_support.py, BFS
  по существующим Markdown. Отдельно проверены все 20 ссылки `#wf-...` из
  таблицы выбора PLAYBOOK против Markdown.anchors(). Это целевая проверка
  поддерживаемых Markdown-конструкций, не независимый renderer/parser.
- Два негативных эксперимента на отдельных временных копиях starter;
  не меняли исходный checker. Дополнительно проверены локальные link uses
  AGENTS/README/PROGRESS/ARCHITECTURE_COVERAGE_DESIGN в корне upstream.

## Доступность

| Проверка | Starter | IQScope |
| --- | --- | --- |
| docs.py | 29 документов, 0 errors/warnings/skipped | 106 документов, 0 errors/warnings/skipped |
| tasks.py | 0 records, no formal errors | 1 record, no formal errors |
| reviews.py | not activated, no formal errors | not activated, no formal errors |
| Ссылки на сценарии PLAYBOOK | 20/20 | 20/20 |
| Markdown под project root, без dot paths, достижимость от L0 | 28/29 | 105/123 |

У starter не достижим только root README (сам ведёт к AGENTS); все 12
файлов docs/development (11 профильных документов и индекс) достижимы.
Из L0 непосредственно открываются DOCUMENTATION, WORKFLOW, PLAYBOOK,
TOOLING, TODO policy, REVIEWER, Review policy, EVIDENCE_POLICY и development
index; BUILD/TESTING/PERFORMANCE через индекс. У IQScope все 11 файлов
docs/development достижимы; BUILD.md и GDI_CI.md — через docs index и
development index; ADR-047/048 также через ARCHITECTURE. Вне маршрута
root README, CONTINUE и 16 Markdown-файлов templates. Это не автоматически
нарушение: README является отдельной входной точкой, CONTINUE — совместимость,
шаблоны необязательны, policies и new могут быть достаточны. В IQScope
templates физически есть, но отсутствует ссылочный маршрут из L0;
целесообразность адресного перехода к ним требует обсуждения.
Восемь общих профильных документов IQScope (DOCUMENTATION, EVIDENCE_POLICY,
PLAYBOOK, REVIEWER, REVIEW_MANAGEMENT_POLICY, TODO_MANAGEMENT_POLICY, TOOLING,
WORKFLOW) совпадают byte-for-byte со starter. Индекс и проектные rules
преднамеренно специфичны. BUILD/TESTING/PERFORMANCE starter — заготовки,
в IQScope заменены применимыми проектными документами. Это корректная
адаптация, не требовать одноимённых копий.

Проверка локальных ссылок в корне upstream: AGENTS 22, README 21,
PROGRESS 28, ARCHITECTURE_COVERAGE_DESIGN 5; ошибок путей/поддерживаемых
anchors не обнаружено. Корневой upstream AGENTS отличен от starter AGENTS.
В нём есть маршрут к design через PROGRESS; правила bootstrap и миграции
относятся к разработке методологии и не обязаны копироваться в целевой проект.

## Матрица основных workflow

Все строки доступны из `AGENTS.md -> PLAYBOOK.md#выбор-сценария`.
Сценарии описывают вход, действия, результат и границы полномочий, с общим
checkpoint. Таблица ниже сопоставляет сценарий с применимыми нормативами,
не утверждает, что сценарий был реально выполнен в этом проходе.

| WF | Сценарий | Нормативный источник и маршрут | Оценка |
| --- | --- | --- | --- |
| 01 | Onboarding | AGENTS/PROGRESS, docs index, DOCUMENTATION | Описан; проектные сведения требуют заполнения |
| 02 | Resume | AGENTS/PROGRESS, TODO/REVIEW records, TOOLING | Описан; сверка реального checkout/evidence |
| 03 | Architecture discovery | SYSTEM_MAP, DOCUMENTATION, WORKFLOW Reuse Before Invention | Описан; нужен ACOV для полноты карты |
| 04 | Design system | DOCUMENTATION, WORKFLOW Consistency Gate, WF-03/05 | Описан; регистрация нового механизма уточнена ACOV-03, ещё не перенесена |
| 05 | Create task | TODO_MANAGEMENT_POLICY, TOOLING | Описан; dedup, ID, permissions |
| 06 | Accept design | TODO policy, architecture contracts, WF-03/04 | Описан; explicit acceptance отдельно от реализации |
| 07 | Implement task | TODO policy, WORKFLOW, applicable maps/contracts/tests | Описан; ACOV gate требует конкретизации |
| 08 | Validate and close | WORKFLOW DoD, TODO policy, EVIDENCE_POLICY, project build/test/perf | Описан; architecture coverage должен иметь проверяемый результат |
| 09 | Experiment | EVIDENCE_POLICY, applicable project build/test/perf | Описан; внешние mapping/permissions проверяются по проекту |
| 10 | Code review | REVIEWER, REVIEW_MANAGEMENT_POLICY, actual contracts/source/tests | Описан; не означает право исправлять |
| 11 | Engineering audit | REVIEWER, Review policy, WF-10 | Описан; нужна явная двунаправленная проверка покрытия ACOV |
| 12 | Export review | Review policy, EVIDENCE_POLICY, forms | Описан; разрешённая выборка, provenance, ограничения |
| 13 | Import review | Review policy, EVIDENCE_POLICY | Описан; manual workflow, не автоматический importer |
| 14 | Triage findings | Review/TODO policies | Описан; dedup, backlinks, dispositions |
| 15 | Re-review | REVIEWER, Review policy, WF-10/11 | Описан; новый ID и reassessment |
| 16 | Change task lifecycle | TODO policy, review dependencies | Описан; reopen/cancel/supersede |
| 17 | Archive | TODO/Review policy | Описан; history, references, identity |
| 18 | Parallel agents | AGENTS, TODO/Review policies | Описан; ownership/reservations, не распределённый lock |
| 19 | Checkpoint and handoff | WORKFLOW, EVIDENCE_POLICY, project-specific publication | Описан; проектный операционный маршрут обязателен |
| 20 | Evidence unavailable | EVIDENCE_POLICY, TOOLING | Описан; непроверенное не считается PASS |

ADR lifecycle описан в DOCUMENTATION и WF-04/06; изменение требований,
контрактов и зависимостей — Consistency Gate / permissions в AGENTS и
WORKFLOW; обновление архитектурной документации — Maintenance/DoD;
миграция — отдельный MIGRATION.md upstream (PLAYBOOK обозначает границу),
не очередная продуктовая TODO по умолчанию. Сборка, CI, coding standards,
performance и deployment/hardware — проектные правила, которые необходимо
согласовать/заполнить при внедрении. Отдельный документ или WF на каждое
действие не требуется сам по себе; важен достаточный нормативный маршрут.

## Негативные проверки

| Мутация на копии | Фактический результат |
| --- | --- |
| Удалены строка выбора WF-20 и весь раздел WF-20 | exit 0, 29 docs, 0 errors/warnings/skipped |
| Удалены PERFORMANCE.md и строка его ссылки в development index | exit 0, 28 docs, 0 errors/warnings/skipped |

Воспроизведение: для каждой проверки свежая копия starter, в первом случае
удалить строку `| Журнал недоступен |` и раздел от `## WF-20 Evidence unavailable`
до `## Граница методологии`, во втором удалить PERFORMANCE.md и строку
`- [PERFORMANCE](PERFORMANCE.md)` из docs/development/README.md. Запустить
`python3 tools/docs.py check` из копии. В отличие от битой ссылки, checker
не имеет независимого ожидаемого множества обязательных workflow и документов.
Это аналог ранее воспроизведённого пропуска L2. Не дефект Markdown parser;
расширение формальной ответственности checker требует согласования.

## Наблюдения, ограничения и открытые вопросы

1. Нормативные документы и маршруты всех 20 задекларированных сценариев
   существуют. Но достижимость файла не равна обязательности чтения
   применимого раздела. В PLAYBOOK есть текстовые названия policies и WF,
   а не везде адресные ссылки; общий индекс и AGENTS дают путь, поэтому
   это возможность улучшения навигации, не отсутствующий workflow.
   В L0 формулировка `при необходимости` для TODO policy уточняется
   профильным WF; необходимо не допустить трактовки обязательного gate
   как факультативного. ACOV-03 принят в design, пока не перенесён в L0.
2. Требуется различать два класса покрытия: архитектурное (механизмы L1–L4)
   и процессное (обязательные сценарии и governing policies). Проверка
   наличия всех ссылок не может установить отсутствие целого workflow.
   Возможные подходы: обязательные маршруты/минимальный набор в каноническом
   контракте, формализованная таблица сценариев, либо отдельный manifest.
   Не фиксировать произвольное число 20 как вечную норму; проектные и
   условные workflow должны иметь явную применимость. Решение открыто.
3. IQScope: GDI publication/CI permissions определены в AGENTS и
   WORKFLOW_IQSCOPE; BUILD и GDI_CI достижимы. Но в этих проектных маршрутах
   нет явной ссылки/locator к инструкции агента GDI 0.8 (`agent.md`,
   `agent-reference.md` в доверенном runtime). GDI_CI описывает в основном
   host commands. Проверенный `gdi.pyz agent ci prepare --help` указывает
   default `--workflow .github/workflows` и возможность явного файла.
   В GDI_CI пример submit без выбора `.github/workflows/ci.yml`. Это
   реальный риск повторить ранее наблюдавшийся выбор дополнительного
   Ubuntu 22.04 workflow. Не выполнять CI для подтверждения. Не переписывать
   GDI runtime; предложить проектную привязку к актуальному руководству
   и согласованной цели Standard CI (путь, профиль, capabilities, permissions).
4. В свежем IQScope действительно шесть карточек L2 и sidecar в индексе L3;
   ResourceBudget содержит актуальное закрытие TODO_001 и Partial для
   интеграции. Четыре новые карточки имеют явное поле Scope, две старые
   RESOURCE_BUDGET/SPECTRAL — нет отдельного явного поля (scope частично в
   тексте). Не объявлять весь P7 принятым. Формат Scope и покрытие ещё
   нужно оценить по принятым нормам после реализации ACOV.
5. В upstream root AGENTS и PROGRESS есть историческое указание master,
   тогда как текущая согласованная ветка dev; starter README содержит
   устаревший checkpoint о P6 recheck pending, хотя P6 принят upstream.
   Это актуальность описания разработки, не пробел универсального workflow.
   Не менять ветку и не выводить новые разрешения из этих текстов.
6. В актуальном опубликованном IQScope README появилось определение ADR,
   но наша таблица L0–L4 пока существует в другом локальном коммите.
   Согласовать сохранение обоих изменений отдельно, не потерять историю.
7. Структурные проверки не подтверждают фактическое следование инструкциям
   новым агентом; нужны адресные fresh-agent сценарии без чата, реальные
   действия на разрешённой задаче и независимое ревью. External evidence
   availability, полные Python regressions, сборка IQScope и CI здесь
   не проверялись. Ни один новый workflow не запускался как end-to-end.

## Рекомендация к последующим согласованиям (не принятая норма)

В ACOV-04 рассмотреть обязательный маршрут L0 не только к архитектурным
представлениям, но и к применимым нормативным правилам разработки. Для
каждого основного сценария определить trigger, обязательные источники,
права, контрольные точки и результат, исключения/неприменимость; не
дублировать полный контракт в AGENTS. Сохранить PLAYBOOK как карту
операций, WORKFLOW как общие нормы, профильные policies как единственные
источники. Проверять обязательность маршрутов и не только ссылки из
существующих документов; выбор способа формализации/диагностики оставить
до ACOV-07/08. При незаполненных правилах либо явно неприменимом процессе
не имитировать успешную работу и не вводить свои разрешения. Отдельно
оценить процессный coverage в DoD, review и регрессиях. P7 остаётся открыт.
