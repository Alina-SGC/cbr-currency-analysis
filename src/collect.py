import time
from datetime import datetime
from pathlib import Path

import pandas as pd
import requests
from bs4 import BeautifulSoup

URL = "https://cbr.ru/currency_base/dynamics/"
DATE_FROM = "02.12.2025"
DATE_TO = "01.12.2026"
CURRENCIES = {"USD": "R01235", "EUR": "R01239", "CNY": "R01375"}
RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"


def get_page(code):
    """Скачивает страницу с курсом одной валюты."""
    params = {
        "UniDbQuery.Posted": "True",
        "UniDbQuery.so": "1",
        "UniDbQuery.mode": "1",
        "UniDbQuery.VAL_NM_RQ": code,
        "UniDbQuery.From": DATE_FROM,
        "UniDbQuery.To": DATE_TO,
    }
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(URL, params=params, headers=headers, timeout=30)
    response.raise_for_status()  # ошибка, если сайт ответил плохо
    return response.text


def parse_table(html, name):
    """Достаёт строки таблицы из HTML."""
    soup = BeautifulSoup(html, "lxml")
    records = []
    for row in soup.select("table.data tr"):
        cells = [td.get_text(strip=True) for td in row.select("td")]
        if len(cells) == 3:  # заголовки пропускаем
            records.append(
                {"data": cells[0], "nominal": cells[1], "curs": cells[2], "cdx": name}
            )
    return records


def collect_all():
    """Собирает все три валюты, между запросами пауза."""
    all_records = []
    for name, code in CURRENCIES.items():
        print("Собираю", name)
        html = get_page(code)
        all_records += parse_table(html, name)
        time.sleep(2)  # пауза, чтобы не нагружать сайт
    return pd.DataFrame(all_records)


def save_raw(df):
    """Сохраняет снимок в data/raw с датой и временем в имени."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = RAW_DIR / f"cbr_rates_raw_{stamp}.csv"
    df.to_csv(path, index=False, encoding="utf-8")
    return path


def main():
    df = collect_all()
    path = save_raw(df)
    print("Сохранено:", path)
    print("Размер:", df.shape)


if __name__ == "__main__":
    main()