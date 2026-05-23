from sqlalchemy.orm import Session
from models.weather import Weather


def bulk_insert_weather(session: Session, records: list[dict]) -> None:
    objects = [Weather(**record) for record in records]
    session.bulk_save_objects(objects)
    session.commit()