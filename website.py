"""Book website: register, log in, add and view books. Run: streamlit run website.py"""
import hashlib
import hmac
import os
import sqlite3

import pandas as pd
import streamlit as st

DB = "website.db"


def run(sql, values=()):
    """Run one SQL command and return any rows."""
    connection = sqlite3.connect(DB)
    try:
        with connection:
            return connection.execute(sql, values).fetchall()
    finally:
        connection.close()


def hash_password(password, salt):
    """Store a scrambled version of the password, never the password itself."""
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600_000)


run("CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, salt BLOB, password BLOB)")
run("CREATE TABLE IF NOT EXISTS my_books (id INTEGER PRIMARY KEY, username TEXT, "
    "title TEXT, author TEXT, price REAL, rating INTEGER)")

st.set_page_config(page_title="My Book Shelf", page_icon="📚")
st.title("📚 My Book Shelf")
user = st.session_state.get("user")

if not user:
    st.write("Keep a record of the books you like. Create an account to begin.")
    register_tab, login_tab = st.tabs(["Register", "Log in"])

    with register_tab, st.form("register"):
        name = st.text_input("Choose a username").strip().lower()
        password = st.text_input("Choose a password (8+ characters)", type="password")
        if st.form_submit_button("Create account"):
            if not name or len(password) < 8:
                st.error("Enter a username and a password of at least 8 characters.")
            else:
                salt = os.urandom(16)
                try:
                    run("INSERT INTO users VALUES (?, ?, ?)",
                        (name, salt, hash_password(password, salt)))
                    st.success("Account created. Now open the Log in tab.")
                except sqlite3.IntegrityError:
                    st.error("That username is taken. Try another one.")

    with login_tab, st.form("login"):
        name = st.text_input("Username").strip().lower()
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Log in"):
            rows = run("SELECT salt, password FROM users WHERE username = ?", (name,))
            if rows and hmac.compare_digest(rows[0][1], hash_password(password, rows[0][0])):
                st.session_state.user = name
                st.rerun()
            else:
                st.error("Wrong username or password.")
    st.stop()

st.sidebar.write(f"Logged in as **{user}**")
if st.sidebar.button("Log out"):
    del st.session_state.user
    st.rerun()

def my_books():
    st.subheader("Add a book")
    with st.form("add_book", clear_on_submit=True):
        title = st.text_input("Book title")
        author = st.text_input("Author")
        price = st.number_input("Price (₹)", min_value=0.0, step=10.0)
        rating = st.slider("Your rating", 1, 5, 3)
        if st.form_submit_button("Save book"):
            if title.strip():
                run("INSERT INTO my_books (username, title, author, price, rating) "
                    "VALUES (?, ?, ?, ?, ?)", (user, title.strip(), author.strip(), price, rating))
                st.success(f"Saved {title.strip()}.")
            else:
                st.error("Enter the book title.")

    st.subheader("Your books")
    rows = run("SELECT title, author, price, rating FROM my_books WHERE username = ?", (user,))
    if rows:
        st.dataframe(pd.DataFrame(rows, columns=["Title", "Author", "Price (₹)", "Stars"]),
                     hide_index=True)
    else:
        st.info("No books yet. Add your first one with the form.")


pages = [st.Page("app.py", title="All books", default=True),
         st.Page("tracker.py", title="Price Tracker"),
         st.Page(my_books, title="My books")]
st.navigation(pages).run()
