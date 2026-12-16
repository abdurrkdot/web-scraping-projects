"""Step 1: walk all listing pages and collect every book's detail-page URL."""
import os
from urllib.parse import urljoin

from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE = os.path.dirname(os.path.abspath(__file__))
START_URL = "https://books.toscrape.com/"
LISTING_DIR = os.path.join(BASE, "html", "listing")
LINKS_FILE = os.path.join(BASE, "links.txt")
HEADLESS = False  


def make_driver():
    options = webdriver.ChromeOptions()
    if HEADLESS:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1920,1080")
    return webdriver.Chrome(options=options)


def main():
    os.makedirs(LISTING_DIR, exist_ok=True)
    driver = make_driver()
    wait = WebDriverWait(driver, 10)
    links = []

    try:
        driver.get(START_URL)
        page = 1
        while True:
            wait.until(EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, "article.product_pod")))
            first = driver.find_element(By.CSS_SELECTOR, "article.product_pod")  # marker, saved BEFORE the click

            html = driver.page_source
            with open(os.path.join(LISTING_DIR, f"page_{page}.html"), "w", encoding="utf-8") as f:
                f.write(html)

            soup = BeautifulSoup(html, "html.parser")
            base = driver.current_url
            for a in soup.select("article.product_pod h3 a"):
                links.append(urljoin(base, a["href"]))
            print(f"Page {page}: total links so far = {len(links)}")

            nxt = driver.find_elements(By.CSS_SELECTOR, "li.next > a")
            if not nxt:  
                break
            nxt[0].click()
            wait.until(EC.staleness_of(first))  
            page += 1
    finally:
        driver.quit()

    with open(LINKS_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(links))
    print("links:", len(links), "unique:", len(set(links)))  


if __name__ == "__main__":
    main()
