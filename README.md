# Лабораторна №3: Міграція БД

## Підготовчий етап: налаштування проєкту

Створено структуру проєкту на основі **Layered Architecture** з наступними шарами:

* `models/` — ORM-моделі SQLAlchemy
* `repositories/` — робота з базою даних (CRUD)
* `services/` — бізнес-логіка
* `ui/` — консольний інтерфейс користувача
* `config/` — налаштування підключення до БД

Написано `docker-compose.yml`, який піднімає два контейнери:
* **PostgreSQL** (порт 5433) — основна БД для розробки
* **MySQL** (порт 3306) — цільова БД для фінальної міграції

Налаштовано підключення через SQLAlchemy у `config/database.py` з використанням змінних середовища з файлу `.env`.

Встановлено залежності: `sqlalchemy`, `alembic`, `pandas`, `psycopg2-binary`, `pymysql`, `python-dotenv`.


## Етап 1: ORM модель, міграція, завантаження даних (гілка: `feature/initial-db`)

Проаналізовано датасет `GlobalWeatherRepository.csv` та відібрано наступні колонки:

* текстова — `country`
* з цілим числом — `wind_degree`
* з дробовим числом — `wind_kph`
* з рядковим значенням (напрямок) — `wind_direction`
* з датою — `last_updated`
* з часом — `sunrise`

Для цього набору колонок створено клас `Weather` у файлі `models/weather.py`, що представляє базову таблицю у БД.

Ініціалізовано **Alembic** (`alembic init alembic`) та налаштовано `alembic.ini` і `alembic/env.py` для підключення до PostgreSQL і автоматичного виявлення моделей.

Згенеровано та застосовано першу міграцію:

alembic revision --autogenerate -m "Initial weather table"
alembic upgrade head

Реалізовано завантаження даних з CSV у шарах `services/` та `repositories/` з використанням `pandas` для читання та фільтрації колонок і `bulk_save_objects` для пакетного запису в PostgreSQL.

---

## Етап 2: Рефакторинг БД — винесення категорії вітру (гілка: `feature/extract-category`)

Відповідно до варіанту виконано рефакторинг таблиці `weather` шляхом винесення даних про вітер в окрему таблицю `wind_data`.

Створено нову ORM-модель `WindData` у файлі `models/wind_data.py` зі зв'язком **One-to-One** до таблиці `weather` через зовнішній ключ `weather_id`.

Рефакторинг виконано у **3 міграції** відповідно до найкращих практик:

**Міграція 1 — створення схеми:**

alembic revision --autogenerate -m "Create WindData table"

Створено таблицю `wind_data` зі стовпцями `id`, `weather_id` (FK), `wind_degree`, `wind_kph`, `wind_direction`.

**Міграція 2 — перенесення даних (Data Migration):**

alembic revision -m "Move wind data"

Написано кастомну міграцію з SQL-запитом у функції `upgrade()`, який копіює дані вітру з таблиці `weather` у `wind_data` через `op.execute()`.

**Міграція 3 — очищення схеми:**

alembic revision --autogenerate -m "Remove wind columns from weather"

Видалено колонки `wind_degree`, `wind_kph`, `wind_direction` з таблиці `weather`.

Після рефакторингу таблиця `weather` містить лише: `id`, `country`, `last_updated`, `sunrise`. Уся інформація про вітер зберігається у пов'язаній таблиці `wind_data`.

---

## Етап 3: Додавання нової фічі — колонка безпеки (гілка: `feature/safety-column`)

До таблиці `wind_data` додано нову колонку `is_safe_to_go_out` типу `Boolean` з `nullable=True` (значення `NULL` означає що розрахунок ще не виконувався).

Згенеровано та застосовано міграцію:

alembic revision --autogenerate -m "Add is_safe_to_go_out column"
alembic upgrade head

У шарі `services/` реалізовано функцію `calculate_safety()`, яка проходить по всіх записах таблиці `wind_data` і встановлює:
* `is_safe_to_go_out = False` — якщо `wind_kph > 30`
* `is_safe_to_go_out = True` — в усіх інших випадках

Логіку розміщено у шарі **Service** (бізнес-логіка), читання та запис даних делеговано шару **Repository** відповідно до принципів Layered Architecture.

## Етап 4: Консольний інтерфейс користувача (гілка: `feature/cli`)

Реалізовано консольний інтерфейс у файлі `ui/console.py` у вигляді безкінечного
циклу `while True`, який приймає від користувача назву країни та дату.

У шарі `repositories/` додано функцію `find_by_country_and_date()`, яка виконує
**JOIN** між таблицями `weather` та `wind_data` з фільтрацією за країною
(регістронезалежний пошук через `ilike`) та датою.

Результат виводиться у форматованому вигляді:
* країна та дата
* час світанку
* швидкість, напрямок та ступінь вітру
* висновок щодо безпеки виходу на вулицю

Введення `exit` завершує роботу програми. При невірному форматі дати або
відсутності записів користувач отримує відповідне повідомлення.

## Етап 5: Міграція на MySQL (гілка: `feature/cross-db-migration`)

Виконано повну міграцію проєкту з PostgreSQL на MySQL без змін у коді
бізнес-логіки чи структурі міграцій.

**Зміни конфігурації:**

У файлі `.env` змінено значення `DATABASE_URL` з PostgreSQL на MySQL

У файлі `alembic.ini` аналогічно оновлено `sqlalchemy.url`.

**Накочування міграцій:**
alembic upgrade head

Всі раніше створені файли міграцій (`Initial weather table`, `Create WindData table`,
`Move wind data`, `Remove wind columns from weather`, `Add is_safe_to_go_out column`)
успішно виконались на MySQL, створивши ідентичну структуру таблиць.

**Наповнення бази:**

Повторно запущено скрипт завантаження CSV та розрахунку колонки безпеки —
дані успішно записано у MySQL.

**Особливості переходу між БД:**

Основна складність — різниця у реалізації типів даних. PostgreSQL створює
нативний тип `ENUM` як окремий об'єкт схеми, тоді як MySQL зберігає його
інакше. Щоб уникнути конфліктів сумісності, у проєкті свідомо використано
`String` замість `Enum` для колонки `wind_direction` — це забезпечило
коректне виконання міграцій на обох БД без змін.