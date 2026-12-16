# Books to Scrape: scraping pipeline

## What it does
Collects the details of all 1000 books on books.toscrape.com (a site made for
scraping practice) and turns them into a clean CSV dataset.

## Pipeline
1. fetch_links.py: walks the 50 listing pages with Selenium and saves 1000 book URLs
2. fetch_books.py: visits each URL and saves its HTML (resume-safe, errors logged, restarts the browser if it dies)
3. parse_books.py: parses the saved HTML with BeautifulSoup into books_detail.csv

Saving the HTML first means parser bugs can be fixed without hitting the site again.

## Output
books_detail.csv: 1000 rows, 9 columns
(title, category, price, stock, upc, product_type, reviews, description, file)

## How to run
    pip install -r ../requirements.txt
    python fetch_links.py
    python fetch_books.py
    python parse_books.py

## What I learned
- Wait for a real element (div.product_main), or a 404 page gets saved as data.
- A Selenium session can die mid-run, so long jobs need a restart and a skip-if-exists check.
- Check the Network tab first: many dynamic pages have a JSON API (see ../apis).
