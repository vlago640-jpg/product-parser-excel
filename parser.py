import time
from datetime import datetime
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


BASE_URL = "https://books.toscrape.com/"
CATALOG_URL_TEMPLATE = "https://books.toscrape.com/catalogue/page-{}.html"


def clean_price(price_text):
    """
    Преобразует цену из текста в число.
    Например: '£51.77' -> 51.77
    """

    cleaned = (
        price_text
        .replace("£", "")
        .replace("Â", "")
        .replace(",", ".")
        .strip()
    )

    try:
        return float(cleaned)
    except ValueError:
        return None


def get_rating(card):
    """
    Получает рейтинг товара из CSS-класса.
    На сайте рейтинг хранится в виде классов: One, Two, Three, Four, Five.
    """

    rating_tag = card.select_one("p.star-rating")

    if not rating_tag:
        return ""

    classes = rating_tag.get("class", [])

    for class_name in classes:
        if class_name != "star-rating":
            return class_name

    return ""


def parse_page(page_number):
    """
    Парсит одну страницу каталога.
    """

    url = CATALOG_URL_TEMPLATE.format(page_number)

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    print(f"Парсю страницу {page_number}: {url}")

    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    products = []
    cards = soup.select("article.product_pod")

    for card in cards:
        title_tag = card.select_one("h3 a")
        price_tag = card.select_one(".price_color")
        availability_tag = card.select_one(".availability")
        link_tag = card.select_one("h3 a")

        title = title_tag.get("title", "").strip() if title_tag else ""
        price_text = price_tag.get_text(strip=True) if price_tag else ""
        price_number = clean_price(price_text)
        availability = availability_tag.get_text(" ", strip=True) if availability_tag else ""
        relative_link = link_tag.get("href", "") if link_tag else ""
        link = urljoin(url, relative_link)
        rating = get_rating(card)

        products.append({
            "Название": title,
            "Цена текстом": price_text,
            "Цена числом": price_number,
            "Наличие": availability,
            "Рейтинг": rating,
            "Ссылка": link,
            "Дата проверки": datetime.now().strftime("%d.%m.%Y %H:%M"),
        })

    return products


def parse_products(pages_count=3):
    """
    Собирает товары с нескольких страниц каталога.
    """

    all_products = []

    for page_number in range(1, pages_count + 1):
        products = parse_page(page_number)
        all_products.extend(products)

        time.sleep(0.5)

    return all_products