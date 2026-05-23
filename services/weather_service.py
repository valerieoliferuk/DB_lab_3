import pandas as pd
from datetime import datetime
from config.database import get_session
from repositories.weather_repository import bulk_insert_weather

CSV_PATH = "GlobalWeatherRepository.csv"

def parse_date(value):
    if pd.isna(value):
        return None
    try:
        return datetime.strptime(str(value).strip()[:10], "%Y-%m-%d").date()
    except Exception:
        return None


def parse_time(value):
    if pd.isna(value):
        return None
    try:
        clean = str(value).strip()
        for fmt in ("%I:%M %p", "%H:%M"):
            try:
                return datetime.strptime(clean, fmt).time()
            except ValueError:
                continue
        return None
    except Exception:
        return None


def load_csv_to_db() -> None:
    df = pd.read_csv(CSV_PATH)

    records = []
    for _, row in df.iterrows():
        record = {
            "country": str(row.get("country", "")).strip()[:100] or None,
            "last_updated": parse_date(row.get("last_updated")),
            "sunrise": parse_time(row.get("sunrise")),
        }
        records.append(record)

    session = get_session()
    try:
        bulk_insert_weather(session, records)
        print(f"Завантажено {len(records)} записів у PostgreSQL.")
    except Exception as e:
        session.rollback()
        print(f"Помилка: {e}")
    finally:
        session.close()