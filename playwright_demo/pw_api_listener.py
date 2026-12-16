"""Playwright: scroll quotes.toscrape.com/scroll and capture the JSON the page loads.

The browser does the scrolling; we read the API responses directly (no HTML parsing).
"""
import csv
import os

from playwright.sync_api import sync_playwright

BASE = os.path.dirname(os.path.abspath(__file__))
OUT_CSV = os.path.join(BASE, "quotes_from_listener.csv")

quotes = []
state = {"has_next": True}  


def on_response(resp):
    if "/api/quotes" in resp.url and resp.status == 200:
        data = resp.json()
        quotes.extend(data["quotes"])
        state["has_next"] = data["has_next"]
        print(resp.url, len(quotes))


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.on("response", on_response)  
        page.goto("https://quotes.toscrape.com/scroll")

        for _ in range(30): 
            if not state["has_next"]:
                break
            page.mouse.wheel(0, 3000)
            page.wait_for_timeout(1000)

        browser.close()

    print("total:", len(quotes)) 
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["text", "author", "tags"])
        writer.writeheader()
        for q in quotes:
            writer.writerow({"text": q["text"], "author": q["author"]["name"],
                             "tags": ",".join(q["tags"])})


if __name__ == "__main__":
    main()
