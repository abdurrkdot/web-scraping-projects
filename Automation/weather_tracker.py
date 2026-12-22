import logging
import os
import time
from datetime import datetime

import pandas as pd
import requests
from dotenv import load_dotenv

BASE = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE,".env"))
TOKEN = os.environ['TELEGRAM_TOKEN']
CHAT_ID = os.environ['TELEGRAM_CHAT_ID']

logging.basicConfig(
    filename=os.path.join(BASE,"tracker.log"),
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

URL = "https://api.open-meteo.com/v1/forecast"
HISTORY = os.path.join(BASE,"weather_history.csv")
REPORT=os.path.join(BASE,"Report.xlsx")
THRESOLD=2.0
CITIES={"DHAKA":(23.81,90.41),"CHATTOGRAM":(22.36,91.78),"SYLHET":(24.9,91.87),"RANGPUR":(25.748565220724085, 89.25994946351732),"RAJSHAHI":(24.375833617957817, 88.60049424445657),"PANCHAGAR":(26.614761816507336, 88.4075800918533)}

def fetch_city(session, name,lat, lon):
    params = {
        "latitude":lat,"longitude":lon,
        "current":"temperature_2m,relative_humidity_2m,wind_speed_10m",
        "timezone":"Asia/Dhaka",
    }
    r = session.get(URL, params=params, timeout=30)
    r.raise_for_status()
    cur = r.json()["current"]
    return {"fetched_at":datetime.now().isoformat(timespec="seconds"),
            "city":name,
            "temperature_c":cur["temperature_2m"],
            "humidity_pct":cur["relative_humidity_2m"],
            "wind_kmh":cur["wind_speed_10m"],  

    }

def save_rows(rows):
    pd.DataFrame(rows).to_csv(HISTORY, mode="a",header=not os.path.exists(HISTORY), index = False)

def build_report():
    df = pd.read_csv(HISTORY)
    latest = df.sort_values("fetched_at").groupby("city").tail(1)
    summary = df.groupby("city")["temperature_c"].agg(["mean","max","min"]).round(1)
    with pd.ExcelWriter(REPORT) as writer:
        latest.to_excel(writer,sheet_name="Latest", index =False )
        df.to_excel(writer, sheet_name="History", index=False)
        summary.to_excel(writer, sheet_name="Summary")

def detect_change(thresold):
    df = pd.read_csv(HISTORY).sort_values("fetched_at")
    df["delta"] = df.groupby("city")["temperature_c"].diff()
    latest = df.groupby("city").tail(1)
    return latest[latest["delta"].abs()>= thresold][["city","temperature_c","delta"]]

def make_message(changes):
    lines = ["Temperature Change Detected:"]
    for _, row in changes.iterrows():
        lines.append(f"{row['city']}: {row['temperature_c']}C ({row['delta']:+.1f}C)")
    return "\n".join(lines)


def send_alert(text):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    r = requests.post(url,data={"chat_id":CHAT_ID,"text":text}, timeout=15)
    if not r.ok:
        raise RuntimeError(f"Telegram error {r.status_code}: {r.text[:200]}")


def main():
    session = requests.Session()
    rows = []
    for name,(lat, lon) in CITIES.items():
        rows.append(fetch_city(session, name, lat, lon))
        time.sleep(1)
    save_rows(rows)
    build_report()
    logging.info("saved %d rows", len(rows))

    changes = detect_change(THRESOLD)
    if not changes.empty:
        send_alert(make_message(changes))
        logging.info("alert sent for %d cities", len(changes))
    else:
        logging.info("no big chnages")


if __name__ == "__main__":
    try:
        main()
        logging.info("run ok")
    except Exception:
        logging.exception("run failed")
        raise
