"""Oscar-winning films 2010-2015 from the AJAX endpoint on scrapethissite.com.

Found in DevTools > Network > Fetch/XHR after clicking a year:
    .../pages/ajax-javascript/?ajax=true&year=2015
"""
import csv
import os
import time

import pandas as pd
import requests

BASE = os.path.dirname(os.path.abspath(__file__))
URL = "https://www.scrapethissite.com/pages/ajax-javascript/"
OUT_CSV = os.path.join(BASE, "oscar_films.csv")
YEARS = range(2010, 2016)  
FIELDS = ["year", "title", "awards", "nominations", "best_picture"]


def main():
    s = requests.Session()
    rows = []

    for year in YEARS:
        r = s.get(URL, params={"ajax": "true", "year": year}, timeout=15)
        r.raise_for_status()
        films = r.json()  
        print(year, len(films))

        for f in films:
            rows.append({
                "year": f["year"],
                "title": f["title"].strip(),  
                "awards": f["awards"],
                "nominations": f["nominations"],
                "best_picture": f.get("best_picture", False),
            })
        time.sleep(1)

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    # quality checks
    df = pd.read_csv(OUT_CSV)
    print("\ntotal:", len(df), "(the page says 87 items)")
    print(df.groupby("year").size())
    print(df["best_picture"].value_counts())
    print("titles with stray spaces:", df["title"].str.contains(r"^\s|\s$").sum())  # expect 0


if __name__ == "__main__":
    main()
