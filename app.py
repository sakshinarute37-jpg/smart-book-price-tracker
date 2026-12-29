"""A web page for exploring the scraped books. Run: streamlit run app.py"""
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Book Explorer", page_icon="📚", layout="wide")
st.title("📚 Book Explorer")
st.write("Search and compare the books collected by my web scraper.")


def load_books():
    return pd.read_csv("books.csv")


try:
    books = load_books()
except FileNotFoundError:
    st.error("books.csv not found. Run python scraper.py first.")
    st.stop()

# Filters
st.sidebar.header("Filters")
search = st.sidebar.text_input("Search by title")
ratings = st.sidebar.multiselect("Star rating", [1, 2, 3, 4, 5], default=[1, 2, 3, 4, 5])
low, high = float(books.price_gbp.min()), float(books.price_gbp.max())
price = st.sidebar.slider("Price (£)", low, high, (low, high))

shown = books[
    books.title.str.contains(search, case=False, regex=False)
    & books.rating.isin(ratings)
    & books.price_gbp.between(*price)
]

if shown.empty:
    st.info("No books match. Try a wider price range or another title.")
    st.stop()

# Summary numbers
col1, col2, col3 = st.columns(3)
col1.metric("Books", len(shown))
col2.metric("Average price", f"£{shown.price_gbp.mean():.2f}")
col3.metric("Cheapest", f"£{shown.price_gbp.min():.2f}")

# Charts
left, right = st.columns(2)
left.subheader("Books per rating")
left.bar_chart(shown.rating.value_counts().sort_index())
right.subheader("Average price per rating (£)")
right.bar_chart(shown.groupby("rating").price_gbp.mean())

# Table with clickable links
st.subheader("Book list")
st.dataframe(
    shown,
    hide_index=True,
    column_config={
        "title": "Title",
        "price_gbp": st.column_config.NumberColumn("Price", format="£%.2f"),
        "rating": "Stars",
        "in_stock": "In stock",
        "url": st.column_config.LinkColumn("Link", display_text="Open"),
    },
)

st.download_button("Download these books", shown.to_csv(index=False), "my_books.csv")

if st.button("Surprise me with a book"):
    pick = shown.sample(1).iloc[0]
    st.success(f"{pick.title}: £{pick.price_gbp:.2f}, {pick.rating} stars")
    st.balloons()
