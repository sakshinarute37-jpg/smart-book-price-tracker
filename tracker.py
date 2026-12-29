"""Price Tracker page: wishlist, target prices, history and alerts."""
import datetime as dt
import os
import sqlite3

import pandas as pd
import streamlit as st


def run(sql, values=()):
    connection = sqlite3.connect("website.db")
    try:
        with connection:
            return connection.execute(sql, values).fetchall()
    finally:
        connection.close()


run("CREATE TABLE IF NOT EXISTS wishlist (username TEXT, url TEXT, target REAL, "
    "PRIMARY KEY (username, url))")
run("CREATE TABLE IF NOT EXISTS history (url TEXT, day TEXT, price REAL, "
    "PRIMARY KEY (url, day))")

user = st.session_state.get("user")
if not user:
    st.info("Please log in from the main website.")
    st.stop()
if not os.path.exists("books.csv"):
    st.error("books.csv not found. Run python scraper.py first.")
    st.stop()

books = pd.read_csv("books.csv").set_index("url")
# The date the data was collected, not the date you open the page
collected = dt.date.fromtimestamp(os.path.getmtime("books.csv")).isoformat()

st.subheader("🔔 Price Tracker")
with st.form("watch"):
    url = st.selectbox("Choose a book", books.index,
                       format_func=lambda u: books.title[u])
    target = st.number_input("Tell me when the price is at or below (£)",
                             min_value=1.0, value=20.0)
    if st.form_submit_button("Add to wishlist"):
        run("INSERT OR REPLACE INTO wishlist VALUES (?, ?, ?)", (user, url, target))
        st.success("Added to your wishlist.")

demo = st.toggle("Demo mode: pretend prices dropped by 50% (not real data)")
watched = run("SELECT url, target FROM wishlist WHERE username = ?", (user,))
if not watched:
    st.info("Your wishlist is empty. Add a book above.")

for url, target in watched:
    if url not in books.index:
        continue
    title, price = books.title[url], float(books.price_gbp[url])
    run("INSERT OR REPLACE INTO history VALUES (?, ?, ?)", (url, collected, price))
    history = run("SELECT day, price FROM history WHERE url = ? ORDER BY day", (url,))
    if demo:
        price = round(price * 0.5, 2)
        history.append(("sample drop", price))

    with st.container(border=True):
        st.markdown(f"**{title}**")
        st.write(f"Price: £{price:.2f} | Your target: £{target:.2f}")
        if price <= target:
            st.success("🎉 Target reached!" + (" (demo)" if demo else ""))
        else:
            st.warning(f"£{price - target:.2f} above your target.")
        chart = pd.DataFrame(history, columns=["Date", "Price"]).set_index("Date")
        st.line_chart(chart)
        if st.button("Remove", key=url):
            run("DELETE FROM wishlist WHERE username = ? AND url = ?", (user, url))
            st.rerun()
