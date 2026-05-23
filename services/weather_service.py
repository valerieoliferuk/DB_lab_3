import pandas as pd
from datetime import datetime
from config.database import get_session
from repositories.weather_repository import bulk_insert_weather

CSV_PATH = "GlobalWeatherRepository.csv"

VALID_WIND_DIRECTIONS = {
    "N", "NE", "E", "SE", "S", "SW", "W", "NW",
    "NNE", "ENE", "ESE", "SSE", "SSW", "WSW", "WNW", "NNW"
}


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


def parse_wind_direction(value):
    if pd.isna(value):
        return None
    val = str(value).strip().upper()
    return val if val in VALID_WIND_DIRECTIONS else None


def load_csv_to_db() -> None:
    df = pd.read_csv(CSV_PATH)

    records = []
    for _, row in df.iterrows():
        record = {
            "country": str(row.get("country", "")).strip()[:100] or None,
            "wind_degree": int(row["wind_degree"]) if pd.notna(row.get("wind_degree")) else None,
            "wind_kph": float(row["wind_kph"]) if pd.notna(row.get("wind_kph")) else None,
            "wind_direction": parse_wind_direction(row.get("wind_direction")),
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