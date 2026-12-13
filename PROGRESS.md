# PROGRESS — Agent-driven development

## Текущее состояние (2026-12-13)

- Самостоятельный репозиторий: `dreamworkerln/agent-driven-development`, ветка `master`.
- Импортирован весь каталог `agent-driven-development/` из `dreamworkerln/iqscope` на `2f7a797d21a5edbb207d7bce93dae177fb9cacfa`.
- Импорт: `e7d052009374bc4f1b523efa1986e9de758e0089`. Все 44 исходных файла совпали по Git blob SHA и mode; исходный LICENSE целевого репозитория сохранён. История исходного проекта остаётся в IQScope; не переносилась целиком.
- D1–D10: starter 0.1 реализован; локальная проверка starter — 26 Markdown документов, 0 ошибок/предупреждений; checker unittest 7/7 PASS на исходном снимке. Инструменты starter не менялись при выделении репозитория.
- D11–D27: согласования №1–8 [модели TODO](TASK_MANAGEMENT_DESIGN.md) приняты и сохранены, включая допустимость внешнего evidence и журналов прогонов. Остались CLI, безопасная запись, проверки ссылок и детали внешнего хранения. tasks.py не реализован.
- 2026-12-13 владелец принял включение Review & Audit Management как третьей самостоятельной подсистемы наряду с Architecture Management и TODO Management. Детали предложены, но не согласованы; после TODO Management перейти к отдельным решениям начиная с D28. См. [проект дополнения](TASK_MANAGEMENT_DESIGN.md).
- Практическое внедрение в IQScope и Chatter не проводилось. Исходная копия в IQScope остаётся историческим резервом, не местом дальнейшей разработки.

## Следующее действие

Завершить согласование TODO Management (следующее №9: CLI и проверки, включая внешний evidence), затем отдельно согласовать Review & Audit Management. Фиксировать каждое принятое решение в этом репозитории. После согласований доработать starter и инструменты, проверить их. Пока не вводить обязательный bootstrap, не менять код/CI пилотных проектов. Работать через GitHub-коннектор по заданию владельца. CI нового репозитория не запускался.

Маршрут: [AGENTS](AGENTS.md) · [README](README.md) · [ROADMAP](ROADMAP.md) · [TASK_MANAGEMENT_DESIGN](TASK_MANAGEMENT_DESIGN.md).
