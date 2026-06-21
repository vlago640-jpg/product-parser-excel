import pandas as pd


KEY_COLUMN = "Ссылка"
PRICE_COLUMN = "Цена числом"
AVAILABILITY_COLUMN = "Наличие"
TITLE_COLUMN = "Название"


def compare_products(old_df, new_df):
    """
    Сравнивает старую и новую таблицу товаров.
    Возвращает список изменений.
    """

    changes = []

    old_items = old_df.set_index(KEY_COLUMN).to_dict("index")
    new_items = new_df.set_index(KEY_COLUMN).to_dict("index")

    old_links = set(old_items.keys())
    new_links = set(new_items.keys())

    added_links = new_links - old_links
    removed_links = old_links - new_links
    common_links = old_links & new_links

    for link in added_links:
        item = new_items[link]

        changes.append({
            "Тип изменения": "Новый товар",
            "Название": item.get(TITLE_COLUMN, ""),
            "Старая цена": "",
            "Новая цена": item.get(PRICE_COLUMN, ""),
            "Старое наличие": "",
            "Новое наличие": item.get(AVAILABILITY_COLUMN, ""),
            "Ссылка": link,
        })

    for link in removed_links:
        item = old_items[link]

        changes.append({
            "Тип изменения": "Товар пропал",
            "Название": item.get(TITLE_COLUMN, ""),
            "Старая цена": item.get(PRICE_COLUMN, ""),
            "Новая цена": "",
            "Старое наличие": item.get(AVAILABILITY_COLUMN, ""),
            "Новое наличие": "",
            "Ссылка": link,
        })

    for link in common_links:
        old_item = old_items[link]
        new_item = new_items[link]

        old_price = old_item.get(PRICE_COLUMN)
        new_price = new_item.get(PRICE_COLUMN)

        old_availability = old_item.get(AVAILABILITY_COLUMN, "")
        new_availability = new_item.get(AVAILABILITY_COLUMN, "")

        if old_price != new_price:
            changes.append({
                "Тип изменения": "Цена изменилась",
                "Название": new_item.get(TITLE_COLUMN, ""),
                "Старая цена": old_price,
                "Новая цена": new_price,
                "Старое наличие": old_availability,
                "Новое наличие": new_availability,
                "Ссылка": link,
            })

        if old_availability != new_availability:
            changes.append({
                "Тип изменения": "Наличие изменилось",
                "Название": new_item.get(TITLE_COLUMN, ""),
                "Старая цена": old_price,
                "Новая цена": new_price,
                "Старое наличие": old_availability,
                "Новое наличие": new_availability,
                "Ссылка": link,
            })

    return changes