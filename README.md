# Smart Book Price Tracker

A Python web app that collects book data from
[books.toscrape.com](https://books.toscrape.com/) (a practice website),
lets users explore books, and tracks prices against their targets.

## Problem it solves

People with limited budgets don't want to keep checking book prices.
This app keeps a wishlist and shows when a price reaches the target.

## Features

- Scrapes titles, prices, ratings, stock status and links
- Retries failed downloads
- User registration and login with hashed passwords
- Book Explorer with search, filters, charts and CSV download
- Wishlist with target prices, price history and on-page alerts
- Personal book list for each user
- Collects book categories and descriptions

## Tools

Python, requests, BeautifulSoup, pandas, SQLite, Streamlit

## Files

| File | Purpose |
|---|---|
| `scraper.py` | Creates `books.csv` |
| `scraper_db.py` | Stores books in SQLite |
| `details.py` | Adds category and description |
| `website.py` | Main website and login |
| `app.py` | Book Explorer |
| `tracker.py` | Price Tracker |

## How to run

```
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
python scraper.py
python -m streamlit run website.py
```

## Note on demo mode

The practice website's prices don't normally change. Demo mode shows a
**simulated** price drop to demonstrate alerts.

## Limitations

- Runs locally
- No email alerts yet
- Prices update only when the scraper is run

## Future improvements

- Budget planner and similar book suggestions
- Automatic daily scraping and email alerts
- Online deployment