from pathlib import Path

import pandas as pd

from parser import parse_products
from compare import compare_products
from excel_style import format_excel_file


PAGES_COUNT = 3
PRODUCTS_FILE = "products.xlsx"
CHANGES_FILE = "changes_report.xlsx"


def save_to_excel(df, filename):
    """
    Сохраняет DataFrame в Excel-файл и применяет оформление.
    """

    df.to_excel(filename, index=False)
    format_excel_file(filename)
    print(f"Файл сохранён: {filename}")


def load_old_products(filename):
    """
    Загружает старый Excel-файл, если он существует.
    """

    if not Path(filename).exists():
        return None

    return pd.read_excel(filename)


def delete_old_changes_report():
    """
    Удаляет старый отчёт изменений, если новых изменений нет.
    """

    changes_path = Path(CHANGES_FILE)

    if changes_path.exists():
        changes_path.unlink()


def main():
    print("Запускаю парсер товаров...")
    print(f"Количество страниц для парсинга: {PAGES_COUNT}")
    print()

    old_df = load_old_products(PRODUCTS_FILE)

    products = parse_products(pages_count=PAGES_COUNT)
    new_df = pd.DataFrame(products)

    print()
    print(f"Найдено товаров: {len(new_df)}")

    if old_df is None:
        print("Старый файл не найден. Это первый запуск.")
        print("Отчёт об изменениях пока не создаётся.")
        delete_old_changes_report()
    else:
        changes = compare_products(old_df, new_df)

        if changes:
            changes_df = pd.DataFrame(changes)
            save_to_excel(changes_df, CHANGES_FILE)
            print(f"Найдено изменений: {len(changes)}")
        else:
            delete_old_changes_report()
            print("Изменений не найдено.")

    save_to_excel(new_df, PRODUCTS_FILE)

    print()
    print("Готово.")


if __name__ == "__main__":
    main()