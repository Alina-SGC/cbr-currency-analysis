import csv
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
SOURCE = DATA / "raw" / "cbr_rates_raw_20261214_172155.csv"
OUT = DATA / "processed"
CODES = {"USD", "EUR", "CNY"}


def parse_rows(rows):
    result = []
    for line, row in rows:
        if any(not value or not value.strip() for value in row.values()):
            raise ValueError(f"Пропуск в строке {line}")
        day = datetime.strptime(row["data"].strip(), "%d.%m.%Y").date()
        code = row["cdx"].strip().upper()
        nominal = int(row["nominal"])
        rate = Decimal(row["curs"].replace(",", "."))
        if nominal <= 0 or not rate.is_finite() or rate <= 0:
            raise ValueError(f"Неверный номинал или курс в строке {line}")
        result.append((code, day, nominal, rate))
    return sorted(result)


def check_keys(rows):
    keys = {(code, day) for code, day, nominal, rate in rows}
    assert rows, "Нет данных"
    assert len(keys) == len(rows), "Повтор валюты и даты, проверьте источник"
    assert {code for code, day in keys} == CODES, "Проверьте валюты"
    assert all(date(2025, 12, 2) <= day <= date(2026, 12, 1)
               for code, day in keys), "Дата вне периода"
    for code in sorted(CODES):
        days = {day for currency, day in keys if currency == code}
        assert len(days) == 247, f"Неполный снимок для {code}"
        assert {date(2025, 12, 2), date(2026, 12, 1)} <= days, "Нет крайних дат"


def check_changes(rows):
    previous = {}
    jumps = 0
    for code, day, nominal, rate in rows:
        value = rate / nominal
        if code in previous:
            change = (value / previous[code] - 1) * 100
            if abs(change) >= 3:
                jumps += 1
                print(code, day, f"{change:+.2f}%")
        previous[code] = value
    return jumps


def save(name, header, rows):
    with (OUT / name).open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(rows)


def main():
    with SOURCE.open(encoding="utf-8-sig", newline="") as file:
        raw = list(csv.DictReader(file))
    # Сравниваем все исходные поля до преобразования типов.
    unique = []
    seen = set()
    for line, row in enumerate(raw, start=2):
        values = tuple(row.values())
        if values not in seen:
            seen.add(values)
            unique.append((line, row))

    rows = parse_rows(unique)
    check_keys(rows)
    jumps = check_changes(rows)
    n = len(rows)
    journal = [
        ["Все", "Убрать полные копии", "Одна запись учитывается один раз",
         len(raw), n, "Число повторных публикаций"],
        ["Все", "Остановка при пропуске", "Все поля нужны для сравнения",
         n, n, "Строки не удаляются"],
        ["data, cdx", "Дата ISO и код в верхнем регистре", "Единый формат ключа",
         n, n, "Исходное написание"],
        ["nominal, curs", "Только положительные числа, запятую заменить точкой",
         "Нулевой курс или номинал невозможен", n, n, "Формат числа"],
        ["cdx, data", "Проверить ключ, валюты, период и 247 дат на валюту",
         "Повторы и пропуски дат искажают сравнение", n, n, "При ошибке остановка"],
        ["curs, nominal", f"Скачки от 3% по модулю: {jumps}. Оставить",
         "Курс может резко измениться", n, n, "Возможная ошибка останется"],
    ]
    OUT.mkdir(exist_ok=True, parents=True)
    save("clean.csv", ["cdx", "data", "nominal", "curs"], rows)
    save("cleaning_journal.csv", ["Поле", "Правило", "Почему", "Строк до",
                                 "Строк после", "Что могли потерять"], journal)
    print(f"Было {len(raw)}, осталось {n}. Полных копий: {len(raw)-n}.")
    print(f"Пропусков и конфликтов нет. Скачков от 3%: {jumps}.")


if __name__ == "__main__":
    main()
