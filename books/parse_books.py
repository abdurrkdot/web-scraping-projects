"""Step 3: parse the saved book pages offline into books_detail.csv (no browser needed)."""
import csv
import glob
import os
import re

import pandas as pd
from bs4 import BeautifulSoup

BASE = os.path.dirname(os.path.abspath(__file__))
HTML_DIR = os.path.join(BASE, "html", "books")
OUT_CSV = os.path.join(BASE, "books_detail.csv")
FIELDS = ["title", "category", "price", "stock", "upc",
          "product_type", "reviews", "description", "file"]


def parse_one(path):
    with open(path, encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    title = soup.select_one("h1").get_text(strip=True)
    category = soup.select("ul.breadcrumb li")[2].get_text(strip=True)  # Home > Books > CATEGORY > title

    price_text = soup.select_one("p.price_color").get_text(strip=True)
    price = float(re.sub(r"[^\d.]", "", price_text))  # "£53.74" -> 53.74

    m = re.search(r"\d+", soup.select_one("p.availability").get_text())
    stock = int(m.group()) if m else None  # "In stock (20 available)" -> 20

    info = {tr.th.get_text(strip=True): tr.td.get_text(strip=True)
            for tr in soup.select("table.table-striped tr")}

    description = None  
    header = soup.select_one("#product_description")
    if header:
        p = header.find_next_sibling("p")
        if p:
            description = p.get_text(strip=True)

    return {
        "title": title,
        "category": category,
        "price": price,
        "stock": stock,
        "upc": info["UPC"],
        "product_type": info["Product Type"],
        "reviews": int(info["Number of reviews"]),
        "description": description,
        "file": os.path.basename(path),
    }


def book_number(path):
    return int(re.search(r"book_(\d+)", path).group(1))


def main():
    paths = sorted(glob.glob(os.path.join(HTML_DIR, "book_*.html")), key=book_number)
    print("files found:", len(paths))

    rows = []
    for path in paths:
        try:
            rows.append(parse_one(path))
        except Exception as e:
            print("FAILED", os.path.basename(path), type(e).__name__, e)

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print("saved rows:", len(rows))

   
    df = pd.read_csv(OUT_CSV)
    print("\nshape:", df.shape)                       
    print("\nmissing values:\n", df.isna().sum())
    print("\nUPC unique:", df["upc"].is_unique)       
    print("\nprice summary:\n", df["price"].describe())
    print("\naverage price by category (top 5):\n",
          df.groupby("category")["price"].mean().round(2).sort_values(ascending=False).head(5))


if __name__ == "__main__":
    main()
