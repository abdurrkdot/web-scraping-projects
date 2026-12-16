"""Playwright: log in to quotes.toscrape.com, then save every page's HTML.

Run this as a .py file from the terminal (not in Jupyter: the sync API fails there).
"""
import os

from playwright.sync_api import sync_playwright

BASE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE, "pages")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        page.goto("https://quotes.toscrape.com/login")
        page.fill("#username", "sina")
        page.fill("#password", "anything")  
        page.click("input[type=submit]")
        page.wait_for_selector("text=Logout")
        print("logged in")

        
        n = 1
        while True:
            page.wait_for_selector("div.quote")
            with open(os.path.join(OUT_DIR, f"pw_page_{n}.html"), "w", encoding="utf-8") as f:
                f.write(page.content())
            print(f"page {n}: {page.locator('div.quote').count()} quotes")

            if page.locator("li.next > a").count() == 0:
                break
            page.click("li.next > a")  
            n += 1

        browser.close() 

if __name__ == "__main__":
    main()
