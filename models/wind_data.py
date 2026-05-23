from sqlalchemy import Column, Integer, Float, String, ForeignKey, Date, Time, Boolean
from sqlalchemy.orm import relationship
from config.database import Base
import enum


class WindData(Base):
    __tablename__ = "wind_data"

    id = Column(Integer, primary_key=True, autoincrement=True)
    weather_id = Column(Integer, ForeignKey("weather.id"), nullable=False, unique=True)
    wind_degree = Column(Integer, nullable=True)
    wind_kph = Column(Float, nullable=True)
    wind_direction = Column(String(10), nullable=True)
    is_safe_to_go_out = Column(Boolean, nullable=True)

    weather = relationship("Weather", back_populates="wind_data")