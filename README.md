# Agile Planner

Личный планировщик задач по методологии Agile. Python 3.11+, SQLite, без внешних зависимостей.

## Возможности
- Бэклог задач с оценкой в story points (ряд Фибоначчи) и приоритетом
- Спринты с целью и границами по датам
- Kanban-доска: Бэклог / К деланию / В работе / Готово
- Расчёт velocity и процента выполнения спринта
- Выгрузка данных в JSON

## Установка

    git clone https://github.com/DimV-09/agile-planner.git
    cd agile-planner

## Запуск

    set PYTHONPATH=src
    python -m agile_planner init
    python -m agile_planner sprint "Спринт 1" --start 2026-12-01 --end 2026-12-14
    python -m agile_planner add "Настроить репозиторий" --points 5 --priority high --sprint 1
    python -m agile_planner move 1 done
    python -m agile_planner board
    python -m agile_planner stats 1

## Тесты

    set PYTHONPATH=src
    python -m unittest discover -s tests -v

## Лицензия
MIT
