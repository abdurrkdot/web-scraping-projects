"""Collect all 100 quotes from the hidden JSON API behind quotes.toscrape.com/scroll (no browser)."""
import csv
import os
import time

import requests

BASE = os.path.dirname(os.path.abspath(__file__))
URL = "https://quotes.toscrape.com/api/quotes" 
OUT_CSV = os.path.join(BASE, "quotes_api.csv")


def main():
    s = requests.Session()  
    rows, page = [], 1
    start = time.time()

    while True:
        t0 = time.time()
        r = s.get(URL, params={"page": page}, timeout=15)
        r.raise_for_status()  
        data = r.json()
        print(f"page {page}: {time.time() - t0:.2f}s")

        for q in data["quotes"]:
            rows.append({
                "text": q["text"],
                "author": q["author"]["name"],
                "tags": ",".join(q["tags"]),
            })

        if not data["has_next"]: 
            break
        page += 1
        time.sleep(1) 

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["text", "author", "tags"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"quotes: {len(rows)} (expect 100) | total time {time.time() - start:.1f}s")


if __name__ == "__main__":
    main()
