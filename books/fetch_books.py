"""Step 2: visit every link in links.txt and save each book page's HTML.

Resume-safe: files that already exist are skipped, so you can rerun after a crash.
Failures are written to errors.log (one line per URL).
"""
import os
import random
import time

from selenium import webdriver
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE = os.path.dirname(os.path.abspath(__file__))
LINKS_FILE = os.path.join(BASE, "links.txt")
OUT_DIR = os.path.join(BASE, "html", "books")
ERROR_LOG = os.path.join(BASE, "errors.log")
HEADLESS = True


def make_driver():
    options = webdriver.ChromeOptions()
    if HEADLESS:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1920,1080")
    return webdriver.Chrome(options=options)


def log_error(url, message):
    with open(ERROR_LOG, "a", encoding="utf-8") as f:
        f.write(f"{url} | {message}\n")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(LINKS_FILE, encoding="utf-8") as f:
        links = [line.strip() for line in f if line.strip()]
    print("links:", len(links))

    driver = make_driver()
    wait = WebDriverWait(driver, 10)

    try:
        for i, url in enumerate(links, 1):
            path = os.path.join(OUT_DIR, f"book_{i}.html")
            if os.path.exists(path):  
                continue

            try:
                driver.get(url)
                wait.until(EC.presence_of_element_located(
                    (By.CSS_SELECTOR, "div.product_main")))
                tmp = path + ".tmp"  
                with open(tmp, "w", encoding="utf-8") as f: 
                    f.write(driver.page_source)
                os.replace(tmp, path)
            except TimeoutException:
                log_error(url, "TimeoutException")
            except Exception as e:
                log_error(url, type(e).__name__)
                try:
                    driver.quit()
                except Exception:
                    pass
                driver = make_driver()
                wait = WebDriverWait(driver, 10)

            time.sleep(random.uniform(0.3, 1)) 
            if i % 50 == 0:
                print(f"{i}/{len(links)} done")
    finally:
        try:
            driver.quit()
        except Exception:
            pass

    print("files saved:", len(os.listdir(OUT_DIR)))  


if __name__ == "__main__":
    main()
