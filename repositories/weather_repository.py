from sqlalchemy.orm import Session
from models.weather import Weather
from models.wind_data import WindData


def bulk_insert_weather(session: Session, records: list[dict]) -> None:
    objects = [Weather(**record) for record in records]
    session.bulk_save_objects(objects)
    session.commit()

def get_all_weather_with_wind(session: Session):
    return (
        session.query(Weather, WindData)
        .join(WindData, Weather.id == WindData.weather_id)
        .all()
    )

def get_all_wind_data(session: Session) -> list[WindData]:
    return session.query(WindData).all()


def update_safety_flag(session: Session, wind_id: int, is_safe: bool) -> None:
    session.query(WindData).filter(WindData.id == wind_id).update(
        {"is_safe_to_go_out": is_safe}
    )

def find_by_country_and_date(session: Session, country: str, date: str):
    from datetime import datetime
    try:
        search_date = datetime.strptime(date.strip(), "%Y-%m-%d").date()
    except ValueError:
        return None

    return (
        session.query(Weather, WindData)
        .join(WindData, Weather.id == WindData.weather_id)
        .filter(
            Weather.country.ilike(f"%{country.strip()}%"),
            Weather.last_updated == search_date
        )
        .all()
    )