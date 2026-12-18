# Agent-driven development

Шаблон для проектов, в которых над кодом работают люди и агенты. Решения,
задачи и результаты проверок хранятся рядом с кодом в Markdown. Новый участник
может открыть `AGENTS.md`, узнать, на чём остановилась работа, и найти
документы и код, которые нужны для его задачи.

## Как начать

- **Новый проект.** Возьмите [starter](starter/README.md) и заполните правила
  проекта в `AGENTS.md`. Укажите, как собирать и проверять код, где искать
  требования и какие действия требуют согласования.
- **Действующий проект.** Начните с [руководства по миграции](MIGRATION.md).
  Оно показывает, как перестроить навигацию и сохранить действующие
  требования, номера задач, историю решений и результаты проверок.
- **Повседневная работа.** В [руководстве по сценариям](starter/docs/development/PLAYBOOK.md)
  описано, как продолжить задачу, найти существующий механизм, подготовить
  изменение и провести ревью, включая [WF-21 — ревизию архитектуры и документации](starter/docs/development/PLAYBOOK.md#wf-21-architecture-and-documentation-audit). Формы документов собраны в [templates](templates/README.md).

## Как устроен проект

| Что нужно найти | Где искать |
| --- | --- |
| Правила работы и текущий шаг | `AGENTS.md` и `PROGRESS.md` |
| Архитектуру | `docs/architecture/SYSTEM_MAP.md` ведёт от карты системы к компонентам, контрактам, коду и тестам. Причины решений хранятся в ADR. [Уровни документации](starter/docs/development/DOCUMENTATION.md) |
| Задачу | `TODO_INVENTORY.md` ведёт к `todos/TODO_NNN_NAME/TODO.md`. В карточке видны объём задачи, состояние и результаты проверки. [Правила ведения задач](starter/docs/development/TODO_MANAGEMENT_POLICY.md) |
| Ревью | [Руководство ревьюера](starter/docs/development/REVIEWER.md) описывает проверку и отчёт. Если в проекте ведётся реестр, записи лежат в `reviews/REVIEW_NNN_NAME/REVIEW.md`. [Правила работы с замечаниями](starter/docs/development/REVIEW_MANAGEMENT_POLICY.md) |
| Результаты проверок | Краткий результат и ревизия остаются в Git, полные логи и артефакты доступны по ссылкам. [Правила хранения результатов](starter/docs/development/EVIDENCE_POLICY.md) |


### Иерархия архитектурной документации

L0 — верхний уровень, L4 — наиболее детализированный. Номер уровня
увеличивается по мере углубления в детали.

| Уровень | Документ / представление | Назначение |
| --- | --- | --- |
| L0 | [AGENTS.md](starter/AGENTS.md) | Точка входа и правила навигации |
| L1 | [SYSTEM_MAP](starter/docs/architecture/SYSTEM_MAP.md) | Карта механизмов системы |
| L2 | [System Cards](starter/docs/architecture/systems/README.md) | Карточки отдельных механизмов |
| L3 | [Specifications](starter/docs/architecture/specifications/README.md) | Подробные спецификации и контракты |
| L4 | Implementation | Исходный код, тесты и детали реализации |

Это логические уровни, а не обязательная глубина каталогов. Подробные
правила: [DOCUMENTATION.md](starter/docs/development/DOCUMENTATION.md).

В starter есть три локальные команды для проверки ссылок и структуры
документации, записей о задачах и отчётов ревью. Команды используют
стандартную библиотеку Python. [Справочник CLI](starter/docs/development/TOOLING.md)

## Практический пилот

В IQScope перенесены starter, правила, tooling и Architecture Coverage.
Продуктовый инкремент BuildInfo прошёл через TODO, локальные проверки и
приёмку владельцем. Независимый ИАР зафиксировал пробелы в его архитектурной
трассировке и в учёте последующего Help → About. Приёмка миграции открыта.
[История пилота](IQSCOPE_P7_REPORT.md) · [Парный ИАР](history/PAIR_IAR.md).

## Разработка методологии

Текущее состояние и следующие шаги описаны в [PROGRESS](PROGRESS.md) и
[ROADMAP](ROADMAP.md). Результаты регрессий и независимых аудитов собраны
в [VALIDATION](VALIDATION.md). Правила работы с этим репозиторием находятся
в [AGENTS.md](AGENTS.md). P7: [Architecture Coverage — принятые решения](ARCHITECTURE_COVERAGE_DESIGN.md),
[технический контракт](TECHNICAL_CONTRACTS.md#11-p7-architecture-coverage-проект-технического-контракта).
История включает [SELF_REVIEW](history/SELF_REVIEW_P7_RECHECK.md), результаты
[12 сценариев](history/P7_AGENT_TRIALS.md) на указанных в отчётах ревизиях и
[парный ИАР upstream и IQScope](history/PAIR_IAR.md). Последний ИАР дал RED
на исходных снимках. Состояние исправлений и ограничения в [PROGRESS](PROGRESS.md).
Отчёты и ранний handoff хранятся в [history/](history/).
