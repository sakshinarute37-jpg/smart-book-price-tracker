"""Scrape books and store them in an SQLite database. Needs scraper.py."""
import sqlite3
import time

import requests

from scraper import START_URL, fetch, parse

SCHEMA = """
CREATE TABLE IF NOT EXISTS books (
    url       TEXT PRIMARY KEY,
    title     TEXT NOT NULL,
    price_gbp REAL NOT NULL,
    rating    INTEGER,
    in_stock  INTEGER
)
"""


def save(connection, books):
    """Add new books and update the ones already stored."""
    with connection:
        connection.executemany(
            "INSERT OR REPLACE INTO books (url, title, price_gbp, rating, in_stock) "
            "VALUES (:url, :title, :price_gbp, :rating, :in_stock)",
            books,
        )


def report(connection):
    total, average = connection.execute(
        "SELECT COUNT(*), AVG(price_gbp) FROM books").fetchone()
    if total == 0:
        print("The database is empty.")
        return
    print(f"\nBooks in database: {total}")
    print(f"Average price: £{average:.2f}")
    print("\nTop 5 cheapest five-star books:")
    query = ("SELECT title, price_gbp FROM books "
             "WHERE rating = 5 ORDER BY price_gbp LIMIT 5")
    for title, price in connection.execute(query):
        print(f"  £{price:.2f}  {title}")


def main():
    session = requests.Session()
    connection = sqlite3.connect("books.db")
    connection.execute(SCHEMA)
    url = START_URL
    while url:
        print("Scraping", url)
        html = fetch(session, url)
        if html is None:
            print("Stopped early: could not download the page.")
            break
        books, url = parse(html, url)
        save(connection, books)
        time.sleep(1)
    report(connection)
    connection.close()


if __name__ == "__main__":
    main()