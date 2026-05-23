import pandas as pd
from config.database import get_session
from models.weather import Weather
from models.wind_data import WindData

CSV_PATH = "GlobalWeatherRepository.csv"

VALID_WIND_DIRECTIONS = {
    "N", "NE", "E", "SE", "S", "SW", "W", "NW",
    "NNE", "ENE", "ESE", "SSE", "SSW", "WSW", "WNW", "NNW"
}


def parse_wind_direction(value):
    if pd.isna(value):
        return None
    val = str(value).strip().upper()
    return val if val in VALID_WIND_DIRECTIONS else None


def fill_wind_data() -> None:
    df = pd.read_csv(CSV_PATH)
    session = get_session()

    try:
        weather_records = session.query(Weather).order_by(Weather.id).all()
        print(f"Знайдено {len(weather_records)} записів у weather.")

        wind_objects = []
        for i, weather in enumerate(weather_records):
            row = df.iloc[i]
            wind = WindData(
                weather_id=weather.id,
                wind_degree=int(row["wind_degree"]) if pd.notna(row.get("wind_degree")) else None,
                wind_kph=float(row["wind_kph"]) if pd.notna(row.get("wind_kph")) else None,
                wind_direction=parse_wind_direction(row.get("wind_direction")),
            )
            wind_objects.append(wind)

        session.bulk_save_objects(wind_objects)
        session.commit()
        print(f"Завантажено {len(wind_objects)} записів у wind_data.")
    except Exception as e:
        session.rollback()
        print(f"Помилка: {e}")
    finally:
        session.close()