import json
import requests

url = "https://api.hh.ru/vacancies?text=python&per_page=2&page=0"
response = requests.get(url)
response.raise_for_status()

data = response.json()

path = "data/raw/hh_page0.json"
with open(path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"Готово. Ответ сохранён в {path}")
print(f"Вакансий в ответе: {len(data.get('items', []))}")
