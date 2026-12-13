# PROGRESS — Agent-driven development

## Текущее состояние (2026-12-13)

- Самостоятельный репозиторий: `dreamworkerln/agent-driven-development`, ветка `master`.
- Импортирован весь каталог `agent-driven-development/` из `dreamworkerln/iqscope` на `2f7a797d21a5edbb207d7bce93dae177fb9cacfa`.
- Импорт: `e7d052009374bc4f1b523efa1986e9de758e0089`. Все 44 исходных файла совпали по Git blob SHA и mode; исходный LICENSE целевого репозитория сохранён. История исходного проекта остаётся в IQScope; не переносилась целиком.
- D1–D10: starter 0.1 реализован; локальная проверка starter — 26 Markdown документов, 0 ошибок/предупреждений; checker unittest 7/7 PASS на исходном снимке. Инструменты starter не менялись при выделении репозитория.
- D11–D27: согласования №1–9 [модели TODO](TASK_MANAGEMENT_DESIGN.md) приняты и сохранены. Концептуальное согласование завершено 2026-12-13; точные технические детали уточнить при реализации. tasks.py не реализован.
- 2026-12-13 владелец принял включение Review & Audit Management как третьей самостоятельной подсистемы наряду с Architecture Management и TODO Management. R1–R9 / D28–D36 приняты 2026-12-13 (структура, reviewer contract, ИАР, metadata, status/verdict, findings, triage, evidence, re-review/history/archive); R10 открыто. Каноническая запись дальнейших согласований: [REVIEW_MANAGEMENT_DESIGN.md](REVIEW_MANAGEMENT_DESIGN.md).
- Практическое внедрение в IQScope и Chatter не проводилось. Исходная копия в IQScope остаётся историческим резервом, не местом дальнейшей разработки.

## Следующее действие

Завершить концептуальное согласование Review & Audit Management: R10 / D37 — REVIEW_INVENTORY, CLI и проверки целостности. TODO Management концептуально согласован. Фиксировать каждое принятое решение в этом репозитории. После согласований доработать starter и инструменты, проверить их. Пока не вводить обязательный bootstrap, не менять код/CI пилотных проектов. Работать через GitHub-коннектор по заданию владельца. CI нового репозитория не запускался.

Маршрут: [AGENTS](AGENTS.md) · [README](README.md) · [ROADMAP](ROADMAP.md) · [TASK_MANAGEMENT_DESIGN](TASK_MANAGEMENT_DESIGN.md) · [REVIEW_MANAGEMENT_DESIGN](REVIEW_MANAGEMENT_DESIGN.md).
