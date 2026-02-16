from dotenv import load_dotenv
import os
import time
import requests
from sqlalchemy import create_engine, text
import json

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
HH_API = "https://api.hh.ru"

# Курсы валют к рублю (примерные, для сравнения зарплат). Можно обновлять.
CURRENCY_TO_RUB = {
    "RUB": 1.0,
    "RUR": 1.0,
    "KZT": 0.18,   # тенге
    "UZS": 0.007,  # узбекский сум
    "USD": 95.0,
    "EUR": 105.0,
    "BYR": 28.0,
    "KGS": 1.0,
    "UAH": 2.5,
}


def to_rub(amount, currency):
    """Перевод суммы в рубли по курсу. Если валюта неизвестна — возвращаем None."""
    if amount is None or not currency:
        return None
    rate = CURRENCY_TO_RUB.get((currency or "").upper())
    if rate is None:
        return None
    return int(round(amount * rate))


def iso_to_mysql_datetime(s):
    """'2026-02-09T10:32:01+0300' -> '2026-02-09 10:32:01' для колонки DATETIME."""
    if not s or not isinstance(s, str):
        return None
    s = s.strip()[:19].replace("T", " ")
    return s if len(s) == 19 else None


def fetch_vacancy_skills(vacancy_id):
    """Дополнительный запрос: детали вакансии, возвращаем список названий навыков."""
    url = f"{HH_API}/vacancies/{vacancy_id}"
    try:
        r = requests.get(url, timeout=10, headers={"User-Agent": "JobAnalytics/1.0"})
        r.raise_for_status()
        data = r.json()
        skills = data.get("key_skills") or []
        return [s.get("name") for s in skills if s.get("name")]
    except Exception:
        return []


def fetch_page(page, search_text="python", per_page=20):
    """Один запрос поиска вакансий: возвращает список items или пустой список."""
    url = f"{HH_API}/vacancies"
    params = {"text": search_text, "per_page": per_page, "page": page}
    try:
        r = requests.get(url, params=params, timeout=15, headers={"User-Agent": "JobAnalytics/1.0"})
        r.raise_for_status()
        data = r.json()
        return data.get("items") or []
    except Exception:
        return []


# Сколько страниц загружать (0 = только первая). per_page до 100.
MAX_PAGES = 50
PER_PAGE = 20
SEARCH_TEXT = "python"

items = []
for page in range(MAX_PAGES):
    page_items = fetch_page(page, search_text=SEARCH_TEXT, per_page=PER_PAGE)
    if not page_items:
        break
    items.extend(page_items)
    time.sleep(0.4)
    print(f"Страница {page + 1}: получено {len(page_items)} вакансий, всего {len(items)}")

engine = create_engine(DATABASE_URL)
added = 0
skipped = 0

for item in items:
    salary = item.get('salary')
    area = item.get('area') or {}
    employer = item.get('employer') or {}
    snippet = item.get('snippet') or {}
    experience_obj = item.get('experience') or {}
    work_format = item.get('work_format')
    employment_obj = item.get('employment') or {}

    id_vacancy = item.get('id')
    title = item.get('name')
    salary_from = salary.get('from') if salary else None
    salary_to = salary.get('to') if salary else None
    salary_currency = salary.get('currency') if salary else None
    salary_from_rub = to_rub(salary_from, salary_currency)
    salary_to_rub = to_rub(salary_to, salary_currency)
    description = snippet.get('responsibility')
    url = item.get('alternate_url')
    city = area.get('name')
    if isinstance(work_format, list) and work_format:
        is_remote_name = work_format[0].get('name') if work_format else None
    else:
        is_remote_name = work_format.get('name') if isinstance(work_format, dict) else None
    is_remote = bool(is_remote_name and 'удален' in (is_remote_name or '').lower())
    name_of_company = employer.get('name')
    experience = experience_obj.get('name')
    employment = employment_obj.get('name')

    with engine.connect() as conn:
        # Уже есть в БД — пропускаем (защита от дубликатов)
        row = conn.execute(
            text("SELECT id FROM vacancies WHERE external_id = :eid"),
            {"eid": str(id_vacancy) if id_vacancy else None},
        ).fetchone()
        if row:
            skipped += 1
            continue

    # Дополнительный запрос: навыки по id вакансии
    skill_names = []
    if id_vacancy:
        skill_names = fetch_vacancy_skills(id_vacancy)
        time.sleep(0.3)

    with engine.connect() as conn:
        conn.execute(
            text("""
                INSERT INTO vacancies (external_id, title, salary_from, salary_to, salary_currency,
                salary_from_rub, salary_to_rub, description, url, published_at,
                city, is_remote, name_of_company, experience, employment, created_at)
                VALUES (:external_id, :title, :salary_from, :salary_to, :salary_currency,
                :salary_from_rub, :salary_to_rub, :description, :url, :published_at,
                :city, :is_remote, :name_of_company, :experience, :employment, :created_at)
            """),
            {
                "external_id": str(id_vacancy) if id_vacancy else None,
                "title": title,
                "salary_from": salary_from,
                "salary_to": salary_to,
                "salary_currency": salary_currency,
                "salary_from_rub": salary_from_rub,
                "salary_to_rub": salary_to_rub,
                "description": description,
                "url": url,
                "published_at": iso_to_mysql_datetime(item.get("published_at")),
                "city": city,
                "is_remote": is_remote,
                "name_of_company": name_of_company,
                "experience": experience,
                "employment": employment,
                "created_at": iso_to_mysql_datetime(item.get("created_at")),
            },
        )
        conn.commit()

        row = conn.execute(text("SELECT LAST_INSERT_ID()")).fetchone()
        vacancy_id = row[0] if row else None

        for name in skill_names:
            if not name or not str(name).strip():
                continue
            name = str(name).strip()
            row = conn.execute(
                text("SELECT id FROM skills WHERE name_of_skill = :name"),
                {"name": name},
            ).fetchone()
            if row:
                skill_id = row[0]
            else:
                conn.execute(
                    text("INSERT INTO skills (name_of_skill) VALUES (:name)"),
                    {"name": name},
                )
                conn.commit()
                res = conn.execute(text("SELECT LAST_INSERT_ID()")).fetchone()
                skill_id = res[0] if res else None
            if vacancy_id and skill_id:
                conn.execute(
                    text("""
                        INSERT IGNORE INTO vacancy_skills (vacancy_id, skill_id)
                        VALUES (:vacancy_id, :skill_id)
                    """),
                    {"vacancy_id": vacancy_id, "skill_id": skill_id},
                )
                conn.commit()
        added += 1

print(f"Готово. Обработано: {len(items)}, добавлено: {added}, пропущено (дубли): {skipped}.")