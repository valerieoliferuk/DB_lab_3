from config.database import get_session
from repositories.weather_repository import find_by_country_and_date


def format_result(weather, wind) -> str:
    safe = wind.is_safe_to_go_out
    if safe is None:
        safe_str = "не визначено"
    elif safe:
        safe_str = "Так, варто виходити"
    else:
        safe_str = "Ні, краще залишитись вдома"

    sunrise = weather.sunrise.strftime("%H:%M") if weather.sunrise else "—"

    return (
        f"\n{'─' * 40}\n"
        f"  Країна:        {weather.country}\n"
        f"  Дата:          {weather.last_updated}\n"
        f"  Світанок:      {sunrise}\n"
        f"  Вітер:         {wind.wind_kph} км/г\n"
        f"  Напрямок:      {wind.wind_direction}\n"
        f"  Ступінь вітру: {wind.wind_degree}°\n"
        f"  Виходити:      {safe_str}\n"
        f"{'─' * 40}"
    )


def run_cli() -> None:
    print("Weather Checker CLI")
    print("Введіть 'exit' щоб вийти.\n")

    session = get_session()

    while True:
        country = input("Введіть країну: ").strip()
        if country.lower() == "exit":
            print("До побачення!")
            break

        date = input("Введіть дату (YYYY-MM-DD): ").strip()
        if date.lower() == "exit":
            print("До побачення!")
            break

        results = find_by_country_and_date(session, country, date)

        if results is None:
            print("Невірний формат дати. Використовуйте YYYY-MM-DD.\n")
            continue

        if not results:
            print(f"Записів для '{country}' на дату '{date}' не знайдено.\n")
            continue

        print(f"\nЗнайдено записів: {len(results)}")
        for weather, wind in results:
            print(format_result(weather, wind))

        print()