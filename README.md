# Тестовое задание: API организационной структуры

## Стек

- Python 3.12
- FastAPI
- SQLAlchemy
- PostgreSQL
- Alembic
- Pydantic
- Pytest
- Docker
- Docker Compose
- Poetry

## Архитектура

Проект разделён на слои:

- `api` — HTTP-роуты FastAPI.
- `schemas` — Pydantic-схемы запросов и ответов.
- `services` — бизнес-логика приложения.
- `repositories` — работа с базой данных.
- `models` — ORM-модели SQLAlchemy.
- `db` — подключение к базе данных и создание сессий.
- `core` — конфигурация приложения и логирование.
- `dependencies` — зависимости FastAPI.


# Структура проекта

```text
org-structure-api/                                      # API организационной структуры
├── 🚫 .gitignore                                      # Исключения для Git
├── 🚫 .dockerignore                                   # Исключения для Docker build context
├── ⚙️ .env.template                                  # Шаблон переменных окружения
├── 📘 README.md                                       # Описание проекта и команд запуска
├── 📦 pyproject.toml                                  # Конфигурация Poetry и зависимостей
├── 🔒 poetry.lock                                     # Зафиксированные версии зависимостей
├── ⚙️ pytest.ini                                      # Конфигурация pytest
├── ⚙️ alembic.ini                                     # Конфигурация Alembic
├── 🐳 Dockerfile                                      # Инструкция сборки Docker-образа приложения
├── 🐳 docker-compose.yml                              # Запуск приложения и PostgreSQL через Docker Compose
│
├── 📂 app/                                            # Основной код приложения
│   ├── 📄 __init__.py                                 # Инициализация Python-пакета app
│   ├── 📄 main.py                                     # Точка входа FastAPI-приложения
│   │
│   ├── 📂 api/                                        # HTTP-слой приложения
│   │   ├── 📄 __init__.py                             # Инициализация модуля api
│   │   └── 📂 v1/                                     # API версии v1
│   │       ├── 📄 __init__.py                         # Инициализация модуля v1
│   │       └── 📄 departments.py                      # Роуты подразделений и сотрудников
│   │
│   ├── 📂 core/                                       # Базовая конфигурация приложения
│   │   ├── 📄 __init__.py                             # Инициализация модуля core
│   │   ├── 📄 config.py                               # Настройки приложения через Pydantic Settings
│   │   └── 📄 logging.py                              # Настройка логирования
│   │
│   ├── 📂 db/                                         # Работа с базой данных
│   │   ├── 📄 __init__.py                             # Инициализация модуля db
│   │   ├── 📄 base.py                                 # Базовая модель SQLAlchemy и импорт моделей
│   │   ├── 📄 mixins.py                               # Общие поля моделей, например created_at
│   │   └── 📄 session.py                              # Создание engine, sessionmaker и DB-сессий
│   │
│   ├── 📂 dependencies/                               # FastAPI-зависимости
│   │   ├── 📄 __init__.py                             # Инициализация модуля dependencies
│   │   └── 📄 departments.py                          # Получение сервисов и зависимостей для роутов
│   │
│   ├── 📂 models/                                     # ORM-модели SQLAlchemy
│   │   ├── 📄 __init__.py                             # Инициализация модуля models
│   │   ├── 📄 department.py                           # Модель Department: подразделение и связь parent/children
│   │   └── 📄 employee.py                             # Модель Employee: сотрудник подразделения
│   │
│   ├── 📂 repositories/                               # Слой доступа к данным
│   │   ├── 📄 __init__.py                             # Инициализация модуля repositories
│   │   ├── 📄 departments.py                          # Запросы к БД для Department
│   │   └── 📄 employees.py                            # Запросы к БД для Employee
│   │
│   ├── 📂 schemas/                                    # Pydantic-схемы API
│   │   ├── 📄 __init__.py                             # Инициализация модуля schemas
│   │   ├── 📄 departments.py                          # Схемы запросов и ответов для подразделений
│   │   └── 📄 employees.py                            # Схемы запросов и ответов для сотрудников
│   │
│   └── 📂 services/                                   # Бизнес-логика приложения
│       ├── 📄 __init__.py                             # Инициализация модуля services
│       └── 📄 departments.py                          # Логика создания, обновления, получения и удаления подразделений
│
├── 📂 alembic/                                        # Миграции базы данных
│   ├── 📄 README                                      # Служебное описание Alembic
│   ├── 📄 env.py                                      # Настройка окружения Alembic
│   ├── 📄 script.py.mako                              # Шаблон генерации миграций
│   └── 📂 versions/                                   # Файлы миграций
│       └── 📄 2026_05_20_1541-2fb54360be2d_create_employee_department_tables.py
│                                                       # Создание таблиц departments и employees
│
└── 📂 tests/                                          # Автоматические тесты
    ├── 📄 conftest.py                                 # Общие pytest-фикстуры
    ├── 📄 factories.py                                # Фабрики тестовых данных
    ├── 📄 fakes.py                                    # Fake-репозитории и вспомогательные объекты
    │
    └── 📂 services/                                   # Unit-тесты сервисного слоя
        ├── 🧪 test_create_department.py               # Тесты создания подразделений
        ├── 🧪 test_create_employee.py                 # Тесты создания сотрудников
        ├── 🧪 test_delete_department.py               # Тесты удаления подразделений
        ├── 🧪 test_get_department_detail.py           # Тесты получения подразделения с деревом
        └── 🧪 test_update_department.py               # Тесты обновления и перемещения подразделений
```

## Запуск

```bash
cp .env.template .env
docker compose up --build -d
```



## API

### Создание подразделения

```bash
curl --location 'http://localhost:8000/api/v1/departments/' \
--header 'Content-Type: application/json' \
--data '{
  "name": "IT",
  "parent_id": null
}'
```

### Создание дочернего подразделения

```bash
curl --location 'http://localhost:8000/api/v1/departments/' \
--header 'Content-Type: application/json' \
--data '{
  "name": "Backend",
  "parent_id": 1
}'
```

### Создание сотрудника в подразделении

```bash
curl --location 'http://localhost:8000/api/v1/departments/1/employees/' \
--header 'Content-Type: application/json' \
--data '{
  "full_name": "Ivan Ivanov",
  "position": "Backend Developer",
  "hired_at": "2024-01-15"
}'
```

### Получение подразделения

```bash
curl --location 'http://localhost:8000/api/v1/departments/1?depth=2&include_employees=true'
```

### Обновление подразделения

```bash
curl --location --request PATCH 'http://localhost:8000/api/v1/departments/2' \
--header 'Content-Type: application/json' \
--data '{
  "name": "Platform",
  "parent_id": 1
}'
```

### Удаление подразделения в режиме cascade

```bash
curl --location --request DELETE 'http://localhost:8000/api/v1/departments/2?mode=cascade'
```

### Удаление подразделения в режиме reassign

```bash
curl --location --request DELETE 'http://localhost:8000/api/v1/departments/2?mode=reassign&reassign_to_department_id=1'
```