# System Map (L1)

Канонический реестр самостоятельных архитектурных механизмов, а не классов
или файлов. Читать перед проектированием; отсутствие строки не доказывает
отсутствие кода. Стабильный ID сохраняется при рефакторинге. Регистрировать
новый механизм до реализации и ссылаться на его адресуемый L2-раздел.
Правила: [DOCUMENTATION](../development/DOCUMENTATION.md).

## Mechanisms

| ID | Mechanism / aliases | Owner / boundary | Implementation | L2 |
| --- | --- | --- | --- | --- |

## Navigation

[System cards](systems/README.md) · [Specifications](specifications/README.md) ·
[Cross-cutting contracts](contracts/README.md) · [Architecture](../ARCHITECTURE.md)

При удалении/замене механизма сохранять его ID и историческую запись в
необязательной таблице `Retired mechanisms` согласно DOCUMENTATION.
