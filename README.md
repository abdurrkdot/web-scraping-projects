# Web scraping and automation projects

Practice projects built while learning scraping with Selenium, Playwright and hidden JSON APIs.
All targets are sites made for scraping practice.

## Projects
| Folder | What it shows |
|---|---|
| `books/` | Full pipeline: Selenium collects 1000 links, saves each page's HTML, BeautifulSoup parses it into a clean CSV |
| `apis/` | Finding hidden JSON APIs in the browser's Network tab and calling them with `requests` |
| `playwright_demo/` | Playwright: login, pagination, and capturing API responses while scrolling |

## Setup
    pip install -r requirements.txt
    python -m playwright install chromium

## Decision rule I follow
1. Data in the static HTML? `requests` + BeautifulSoup.
2. A JSON API in the Network tab? `requests` with a `Session`.
3. API needs cookies or a login? Playwright, capture the responses.
4. Content only built by JavaScript? Playwright or Selenium, save the HTML, parse offline.
