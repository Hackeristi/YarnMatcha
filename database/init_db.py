"""
Tworzy bazę danych yarn.db od nowa.

Jak działa poniższy init_db:
1. jesli istnieje baza usuwa ją i tworzy nową,
2. tworzy tabele na podstawie pliku schema.sql,
3. wpisuje dane słownikowe z pliku seed.sql,
4. wczytuje włóczki z arkusza "wloczki" w pliku wloczki.xlsx.

Uruchomienie: python database/init_db.py.
"""

import sqlite3
from pathlib import Path

from openpyxl import load_workbook

FOLDER = Path(__file__).parent
DATABASE_FILE = FOLDER / "yarn.db"
SCHEMA_FILE = FOLDER / "schema.sql"
SEED_FILE = FOLDER / "seed.sql"
EXCEL_FILE = FOLDER / "wloczki.xlsx"
EXCEL_SHEET = "wloczki"

ALLOWED_STRUCTURES = ["smooth", "fluffy", "fancy"]


def run_sql_file(connection, file_path):
    with open(file_path, encoding="utf-8") as file:
        sql_text = file.read()
    connection.executescript(sql_text)


def read_yarns_from_excel():
    if not EXCEL_FILE.exists():
        raise SystemExit(f"Nie znaleziono pliku {EXCEL_FILE}")

    workbook = load_workbook(EXCEL_FILE, data_only=True)
    if EXCEL_SHEET not in workbook.sheetnames:
        raise SystemExit(f"W pliku {EXCEL_FILE.name} nie ma arkusza '{EXCEL_SHEET}'")
    sheet = workbook[EXCEL_SHEET]

    column_names = []
    for cell in sheet[1]:
        column_names.append(cell.value)

    yarns = []
    row_number = 1
    for row_values in sheet.iter_rows(min_row=2, values_only=True):
        row_number = row_number + 1
        is_empty = True
        for value in row_values:
            if value is not None and str(value).strip() != "":
                is_empty = False
        if is_empty:
            continue

        yarn = {"excel_row": row_number}
        for index in range(len(column_names)):
            yarn[column_names[index]] = row_values[index]
        yarns.append(yarn)

    return yarns

def text_or_none(value):
    if value is None:
        return None
    text = str(value).strip()
    if text == "":
        return None
    return text


def parse_machine_wash(value):
    text = str(value).strip().lower()
    if text == "yes":
        return 1
    if text == "no":
        return 0
    raise ValueError(f"machine_wash musi być 'yes' albo 'no', a jest '{value}'")


def parse_composition(text):
    composition = []
    total_percentage = 0

    for part in str(text).split(","):
        part = part.strip()
        if part == "":
            continue
        if ":" not in part:
            raise ValueError(f"w składzie brakuje dwukropka przy '{part}' (format: surowiec:procent)")

        fiber_name, percentage_text = part.split(":")
        fiber_name = fiber_name.strip().lower()
        percentage = int(percentage_text.strip())

        composition.append((fiber_name, percentage))
        total_percentage = total_percentage + percentage

    if total_percentage != 100:
        raise ValueError(f"skład sumuje się do {total_percentage}%, a powinien do 100%")

    return composition


def find_weight_category(connection, meters_per_100g):
    cursor = connection.execute(
        """
        SELECT id FROM yarn_weight
        WHERE ? >= meters_from
          AND (meters_to IS NULL OR ? < meters_to)
        """,
        (meters_per_100g, meters_per_100g),
    )
    result = cursor.fetchone()
    if result is None:
        raise ValueError(f"brak kategorii grubości dla {meters_per_100g:.0f} m/100 g")
    return result[0]


def load_fiber_ids(connection):
    fiber_ids = {}
    for fiber_id, fiber_name in connection.execute("SELECT id, name FROM fiber"):
        fiber_ids[fiber_name] = fiber_id
    return fiber_ids


def add_yarn(connection, yarn, fiber_ids):
    name = text_or_none(yarn["name"])
    brand = text_or_none(yarn["brand"])
    yardage = int(yarn["yardage_m"])
    weight = int(yarn["weight_g"])
    price = float(yarn["price_per_skein"])
    machine_wash = parse_machine_wash(yarn["machine_wash"])
    gauge = text_or_none(yarn["gauge"])
    link = text_or_none(yarn["link"])

    structure = text_or_none(yarn["structure"])
    if structure is not None:
        structure = structure.lower()
        if structure not in ALLOWED_STRUCTURES:
            raise ValueError(f"structure musi być jednym z {ALLOWED_STRUCTURES}, a jest '{structure}'")

    composition = parse_composition(yarn["composition"])
    for fiber_name, percentage in composition:
        if fiber_name not in fiber_ids:
            raise ValueError(f"nieznany surowiec '{fiber_name}' – dodaj go najpierw w seed.sql")

    meters_per_100g = yardage / weight * 100
    weight_category = find_weight_category(connection, meters_per_100g)

    cursor = connection.execute(
        """
        INSERT INTO yarn (name, brand, id_yarn_weight, yardage_m, weight_g,
                          price_per_skein, machine_wash, structure, gauge, link)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (name, brand, weight_category, yardage, weight,
         price, machine_wash, structure, gauge, link),
    )
    new_yarn_id = cursor.lastrowid

    for fiber_name, percentage in composition:
        connection.execute(
            "INSERT INTO composition (id_yarn, id_fiber, percentage) VALUES (?, ?, ?)",
            (new_yarn_id, fiber_ids[fiber_name], percentage),
        )


def print_table_sizes(connection):
    print("\nLiczba wierszy w tabelach:")
    cursor = connection.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
    )
    for (table_name,) in cursor.fetchall():
        count = connection.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
        print(f"  {table_name}: {count}")


def main():
    if DATABASE_FILE.exists():
        DATABASE_FILE.unlink()

    connection = sqlite3.connect(DATABASE_FILE)
    connection.execute("PRAGMA foreign_keys = ON")

    run_sql_file(connection, SCHEMA_FILE)
    run_sql_file(connection, SEED_FILE)
    connection.commit()

    print(f"Import włóczek z {EXCEL_FILE.name}:")
    fiber_ids = load_fiber_ids(connection)
    added = 0
    skipped = 0

    for yarn in read_yarns_from_excel():
        name = text_or_none(yarn["name"])
        if name is None or name.startswith("#"):
            continue

        try:
            add_yarn(connection, yarn, fiber_ids)
            connection.commit()
            added = added + 1
        except (ValueError, TypeError, KeyError, sqlite3.Error) as error:
            connection.rollback()
            skipped = skipped + 1
            print(f"  Wiersz {yarn['excel_row']} ({name}): pominięty – {error}")

    print_table_sizes(connection)
    connection.close()

    print(f"\nGotowe: {DATABASE_FILE.name} (dodane włóczki: {added}, pominięte: {skipped})")


if __name__ == "__main__":
    main()