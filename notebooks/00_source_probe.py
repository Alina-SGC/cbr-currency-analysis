"""Пробный срез источника для ДЗ 1.
Источник: Банк России, «Динамика официального курса заданной валюты»
https://www.cbr.ru/currency_base/dynamics/
Период проекта: 02.12.2025 - 01.12.2026.
"""

import io
import pandas as pd
import requests

url = "https://www.cbr.ru/currency_base/dynamics/"
params = {
    "UniDbQuery.Posted": "True",
    "UniDbQuery.so": "1",
    "UniDbQuery.mode": "1",
    "UniDbQuery.VAL_NM_RQ": "R01235",  # доллар США
    "UniDbQuery.From": "02.12.2025",
    "UniDbQuery.To": "01.12.2026",
}
headers = {"User-Agent": "Mozilla/5.0"}

response = requests.get(url, params=params, headers=headers, timeout=30)
print(f"Статус ответа: {response.status_code}")

tables = pd.read_html(io.StringIO(response.text), flavor="lxml")
print(f"Найдено таблиц на странице: {len(tables)}")

df = tables[0]
print("\n head()")
print(df.head().to_string(index=False))

print(f"\n shape \n{df.shape[0]} строк x {df.shape[1]} столбцов")

print("\n info() ")
df.info()

print(
    "Проблемы, требующие очистки: служебные строки заголовка попадают в тело таблицы; "
    "курс приходит без запятой в виде целого числа (823692 вместо 82,3692) "
    "нужен пересчёт делением на 10000; даты идут в обратном порядке и хранятся как строки "
    "нужна сортировка и приведение к типу даты."
)