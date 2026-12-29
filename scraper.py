"""Scrape book data from books.toscrape.com (a practice site) into a CSV file."""
import logging
import time
from urllib.parse import urljoin

import pandas as pd
import requests
from bs4 import BeautifulSoup

START_URL = "https://books.toscrape.com/"
RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def fetch(session, url):
    """Download one page, trying up to 3 times."""
    for attempt in range(1, 4):
        try:
            response = session.get(url, timeout=10)
            response.raise_for_status()
            response.encoding = "utf-8"
            return response.text
        except requests.RequestException as error:
            logging.warning("Attempt %d failed for %s: %s", attempt, url, error)
            time.sleep(attempt * 2)
    return None


def parse(html, page_url):
    """Return the books on a page and the next page's URL (or None)."""
    soup = BeautifulSoup(html, "html.parser")
    books = []
    for card in soup.select("article.product_pod"):
        link = card.select_one("h3 a")
        price = card.select_one(".price_color").text
        books.append({
            "title": link["title"],
            "price_gbp": float(price.lstrip("£")),
            "rating": RATINGS.get(card.select_one("p.star-rating")["class"][1]),
            "in_stock": "In stock" in card.select_one(".availability").text,
            "url": urljoin(page_url, link["href"]),
        })
    next_link = soup.select_one("li.next a")
    next_url = urljoin(page_url, next_link["href"]) if next_link else None
    return books, next_url


def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    session = requests.Session()
    url, books = START_URL, []

    while url:
        logging.info("Scraping %s", url)
        html = fetch(session, url)
        if html is None:
            logging.error("Stopping early, the results are incomplete.")
            break
        page_books, url = parse(html, url)
        books.extend(page_books)
        time.sleep(1)  # be polite to the server

    if not books:
        logging.error("No books collected.")
        return

    data = pd.DataFrame(books)
    data.to_csv("books.csv", index=False)
    print(f"\nSaved {len(data)} books to books.csv")
    print(f"Average price: £{data.price_gbp.mean():.2f}")
    print(data.groupby("rating").price_gbp.mean().round(2))


if __name__ == "__main__":
    main()
