# Weather tracker (automation demo)

Fetches current weather for 6 cities in Bangladesh, keeps a history, builds an
Excel report, and sends a Telegram alert when a city's temperature changes by
2 °C or more between two readings.

## Pipeline
fetch (Open-Meteo API) → append to history CSV → Excel report → detect change → Telegram alert

## How to run
    pip install -r ../requirements.txt
    copy .env.example to .env and fill in your own values
    python weather_tracker.py

The script is meant to run on a schedule (Windows Task Scheduler).

## What I learned
- Append to the history file, never overwrite it, so data builds up
- Secrets live in `.env` and never go into Git
- Scheduled jobs need logging and retries, because nobody is watching them

Weather data by Open-Meteo.com