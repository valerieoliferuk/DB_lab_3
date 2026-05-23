from sqlalchemy import case
from config.database import get_session
from models.wind_data import WindData


def calculate_safety() -> None:
    session = get_session()
    try:
        session.query(WindData).update(
            {
                WindData.is_safe_to_go_out: case(
                    (WindData.wind_kph > 30, False),
                    else_=True
                )
            },
            synchronize_session=False
        )
        session.commit()
        print("Готово! Колонку is_safe_to_go_out оновлено.")
    except Exception as e:
        session.rollback()
        print(f"Помилка: {e}")
    finally:
        session.close()