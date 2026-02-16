# Аналитика рынка вакансий

Портфолио-проект: Python ETL → MySQL → Power BI (вакансии с hh.ru).

## Как запустить

1. Скопируй `.env.example` в `.env`, укажи `DATABASE_URL` (MySQL).
2. Создай БД и выполни скрипты в `sql/schema/` и `sql/views/`.
3. Установи зависимости: `pip install -r requirements.txt`
4. Запуск ETL: `python scripts/test_connections.py`

## Структура

```
├── scripts/           # ETL: test_connections.py (загрузка с hh.ru), fetch_hh_page.py
├── sql/
│   ├── schema/        # 01_tables.sql — таблицы vacancies, skills, vacancy_skills
│   └── views/         # v_salary_by_city, v_top_skills, v_vacancies_daily
├── data/raw/          # сырые JSON (в репо не коммитятся)
├── requirements.txt
└── .env.example       # шаблон для .env (DATABASE_URL)
```

- **БД:** MySQL, дашборд в Power BI (подключение к тем же таблицам и представлениям).
