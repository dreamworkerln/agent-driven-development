# Источники и план пилотов управления задачами

Выдержки из [проекта решений D11–D27](../TASK_MANAGEMENT_DESIGN.md).
Поручения и ограничения ниже относятся к обсуждениям декабря 2026 года.
Они не определяют текущие полномочия агента.

## Опыт LoRa Chatter

Изучены документы ветки `dev_chat_binary` в `dreamworkerln/lora-sack-protocol`:
[TODO policy][chatter-policy], [inventory][chatter-inventory],
[PROGRESS][chatter-progress], [каталог todos][chatter-todos], задачи
[038][chatter-038], [045][chatter-045], [046][chatter-046], [047][chatter-047].
Полезны стабильные ID, явные scope/non-goals, implementation/validation gates,
exact revisions, тематические details/evidence, отдельный компактный PROGRESS.

Наблюдения по выборке на 2026-12-12 (не аудит всех задач/firmware):

- 46 нумерованных задач, последний TODO_047; TODO_018 ранее использован и
  не переиспользуется (согласно inventory). Сохранять такие исторические ID.
- PROGRESS — 96 строк, policy — 739, inventory — 1279; короткие TODO_046/047
  — 40/107, TODO_045 — 290, TODO_038 — 656 строк. Inventory снова стал
  монолитом: старые планы, review, эксперименты и статусы смешаны с реестром.
- TODO_038 закрыт в ограниченном scope 2026-12-07; начало inventory это отражает,
  но старый `Current next-action order` требует его выполнения, PROGRESS от
  2026-11-24 отстаёт. TODO registry заканчивается на 045, хотя 046/047 уже есть.
  Это конкретные примеры риска дублирования статусов и устаревших указаний.
- TODO_038_DETAILS полезен для больших задач, но не устраняет накопление истории
  в основном файле, если текущая карточка не отделена от dated checkpoints.

Вывод: перенять принципы, не копировать существующие файлы как готовую политику.
IQScope и Chatter пока не мигрировать; переносить Chatter только по отдельному
заданию после пилота IQScope, сохранив TODO-ID и исходные evidence.

## Размещение политики и пример номера задачи

Никаких обязательных пустых директорий или фиктивных записей. Политика в
`docs/development/` вместо корня Chatter; PROJECT_ROOT определяется явным
корнем проекта, не каталогом policy. Учитывать самостоятельные подпроекты.

Не утверждает номер задачи IQScope. Не хранить вычисляемый scheduling вручную
как второй источник истины.

## Источники для обсуждения ревью

Сначала завершить согласование TODO Management, затем отдельно детализировать
REVIEW Management блоком решений начиная с D28. Принято именно включение
подсистемы и порядок дальнейших согласований, не все предложенные ниже
форматы, статусы и CLI-контракты. Реализация пока не начата.

Владелец предложил включить существующий механизм Chatter: отдельные reports
в reviews/ с evidence, независимый REVIEW-ID, reviewer operating contract,
review management policy, инженерный аудит реализации (ИАР / implementation
engineering audit) и команду «разбери ревью на TODO». Это дополнительное
направление, не автоматически утверждённые новые нормы D11–D27.

Изученные документы Chatter зафиксированы на ref
470cde09b61bd2ac9428d0492bf3842434e8917a:
- [REVIEWER.md](https://github.com/dreamworkerln/lora-sack-protocol/blob/470cde09b61bd2ac9428d0492bf3842434e8917a/chatter/REVIEWER.md)
- [REVIEW_MANAGEMENT_POLICY.md](https://github.com/dreamworkerln/lora-sack-protocol/blob/470cde09b61bd2ac9428d0492bf3842434e8917a/chatter/REVIEW_MANAGEMENT_POLICY.md)
- [REVIEW_INVENTORY.md](https://github.com/dreamworkerln/lora-sack-protocol/blob/470cde09b61bd2ac9428d0492bf3842434e8917a/chatter/REVIEW_INVENTORY.md)
- [reviews/](https://github.com/dreamworkerln/lora-sack-protocol/tree/470cde09b61bd2ac9428d0492bf3842434e8917a/chatter/reviews)

Наблюдение: реестр содержит REVIEW_001–013, включая независимые и self-review,
snapshot/диапазонные ИАР, импорт и повторные проверки. Существуют отдельно
reviews/evidence и ссылки на TODO. Есть пример различия между номером
внешнего импортированного отчёта и локальным ID, а также dirty patch identity,
scoped verdict и незакрытые hardware gates. Проверены политики, реестр и
листинг каталога; это не аудит всех отчётов, исходников или hardware evidence.

Не копировать специфичные для Chatter RF/GDI/CI правила как универсальные.

N/A/UNKNOWN, scope, coverage/exclusions, авторство independent/self/imported,
severity, location, failure scenario, impact, confidence, evidence и acceptance
criteria findings. Предлагаемые отдельные оси из Chatter: review status
IN_PROGRESS/COMPLETE/BLOCKED/CANCELLED; scoped verdict
NOT_ISSUED/GREEN/RED/INCONCLUSIVE. COMPLETE + RED допустимо; GREEN в software
scope не закрывает hardware/release gates. Исторический verdict не изменяется
после fixes; повторный проход с новым ID проверяет прежние findings и ищет
новые, допускает FIXED/STILL_PRESENT/RETRACTED/NOT_CHECKED со ссылками.


## Следующий шаг на момент обсуждения

Открыто: определить собственные решения Review Management начиная с D28,
форму metadata/inventory/triage, границы policy и универсального reviewer
prompt, интерфейс CLI/checker и практическую проверку. Не начинать реализацию
или миграцию Chatter без согласования. По принятому порядку TODO Management концептуально согласован (№1–9);
следующий шаг — детализировать Review Management.

## План переноса и ограничения продуктовых работ

1. Открыть README, этот документ, D1–D10 (starter documentation/workflow),
   MIGRATION, VALIDATION, REFERENCES и текущие starter/tools/templates/tests.
2. Согласования TODO Management №1–9 (D11–D27) и Review Management R1–R10
   (D28–D37, включая уточнение R10.1) завершены 2026-12-13. Следующий шаг:
   интеграционный анализ D1–D37 перед реализацией обеих подсистем.
5. Проверить переносимость шаблона в чистом starter, commit/publish по workflow
   самостоятельного репозитория методологии. Только затем начать миграцию IQScope, не теряя ни одного ранее
   утверждённого решения, TODO/ADR ID, unique evidence или ограничения.
6. В пилоте сравнить объём контекста и навигацию на нескольких задачах,
   проверить Task Deduplication и Architecture Reuse, точность статусов и
   восстанавливаемость работы без чата. Доработать шаблон по результатам;
   эффективность пока не подтверждена. Перенос в отдельный репозиторий уже
   выполнен по решению владельца от 2026-12-12; адаптация Chatter — отдельное
   действие после пилота.

Все несвязанные продуктовые работы приостановлены до завершения шаблона и
его проверки. Специфический порядок IQScope сохраняется в ROADMAP/PROGRESS
хост-проекта, не в универсальной политике.

[chatter-policy]: https://github.com/dreamworkerln/lora-sack-protocol/blob/dev_chat_binary/chatter/TODO_MANAGEMENT_POLICY.md
[chatter-inventory]: https://github.com/dreamworkerln/lora-sack-protocol/blob/dev_chat_binary/chatter/TODO_INVENTORY.md
[chatter-progress]: https://github.com/dreamworkerln/lora-sack-protocol/blob/dev_chat_binary/chatter/PROGRESS.md
[chatter-todos]: https://github.com/dreamworkerln/lora-sack-protocol/tree/dev_chat_binary/chatter/todos
[chatter-038]: https://github.com/dreamworkerln/lora-sack-protocol/blob/dev_chat_binary/chatter/todos/TODO_038_BLE_STACK_AUDIT_AND_INGRESS_SAFETY.md
[chatter-045]: https://github.com/dreamworkerln/lora-sack-protocol/blob/dev_chat_binary/chatter/todos/TODO_045_ARCHITECTURE_CAPABILITY_MAP_AND_REUSE_GATE.md
[chatter-046]: https://github.com/dreamworkerln/lora-sack-protocol/blob/dev_chat_binary/chatter/todos/TODO_046_COMPRESS_REPEATED_FAULT_LOGS.md
[chatter-047]: https://github.com/dreamworkerln/lora-sack-protocol/blob/dev_chat_binary/chatter/todos/TODO_047_SELECTIVE_ACK.md

## Исходное поручение по Review Management

Из [проекта решений D28–D37](../REVIEW_MANAGEMENT_DESIGN.md) на момент обсуждения.

Реализация после согласования обеих подсистем; пилотные проекты не изменять.
