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