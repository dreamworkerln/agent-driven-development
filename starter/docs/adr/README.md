# ADR index

| ID | Title | Status | Current specification | Supersedes / superseded by |
| --- | --- | --- | --- | --- |
| — | Пока нет записей | — | — | — |

Сохранять ID при миграции. Формат новых файлов `ADR-NNN-topic.md`, уникальный
числовой ID, не переиспользовать старый номер. Решение и исторический контекст
не перезаписывать задним числом; superseded ADR остаётся со ссылкой на замену.
Текущие нормы — [specifications](../architecture/specifications/README.md) и
[contracts](../architecture/contracts/README.md).

Обратный поиск active/archive TODO: `python3 tools/tasks.py related-adr ADR-001`
(подставить фактический ID). Отношения хранятся в TODO, не в отдельном реестре.
См. [TODO policy](../development/TODO_MANAGEMENT_POLICY.md#architecture-coverage-and-adr-traceability).
