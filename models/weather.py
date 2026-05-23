import enum
from sqlalchemy import Column, Integer, String, Float, Date, Time, Enum
from config.database import Base


class WindDirection(enum.Enum):
    N = "N"
    NE = "NE"
    E = "E"
    SE = "SE"
    S = "S"
    SW = "SW"
    W = "W"
    NW = "NW"
    NNE = "NNE"
    ENE = "ENE"
    ESE = "ESE"
    SSE = "SSE"
    SSW = "SSW"
    WSW = "WSW"
    WNW = "WNW"
    NNW = "NNW"


class Weather(Base):
    __tablename__ = "weather"

    id = Column(Integer, primary_key=True, autoincrement=True)
    country = Column(String(100), nullable=False)
    wind_degree = Column(Integer, nullable=True)
    wind_kph = Column(Float, nullable=True)
    wind_direction = Column(String(10), nullable=True)
    last_updated = Column(Date, nullable=True)
    sunrise = Column(Time, nullable=True)