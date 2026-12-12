# HabitTracker

REST API для управления полезными привычками. Проект разработан на Django REST Framework и поддерживает регистрацию пользователей, JWT-аутентификацию, создание и управление привычками, просмотр публичных привычек и автоматическую обработку фоновых задач через Celery.

Проект контейнеризирован с помощью Docker и Docker Compose. CI/CD реализован на GitHub Actions: автоматическое тестирование, проверка качества кода, сборка и публикация Docker-образа, развёртывание на сервере Yandex Cloud.

## Содержание

- [Возможности](#возможности)
- [Технологический стек](#технологический-стек)
- [Структура проекта](#структура-проекта)
- [Настройка окружения](#настройка-окружения)
- [Локальный запуск через Docker Compose](#локальный-запуск-через-docker-compose)
- [Управление контейнерами](#управление-контейнерами)
- [API](#api)
- [JWT-аутентификация](#jwt-аутентификация)
- [Модель привычки и валидация](#модель-привычки-и-валидация)
- [Фоновые задачи](#фоновые-задачи)
- [Тестирование](#тестирование)
- [Проверка качества кода](#проверка-качества-кода)
- [CI/CD](#cicd)
- [Развёртывание на Yandex Cloud](#развёртывание-на-yandex-cloud)

---

## Возможности

- Регистрация пользователей.
- JWT-аутентификация.
- Получение информации о текущем пользователе.
- Создание, просмотр, изменение и удаление привычек.
- Привязка привычек к пользователям.
- Разделение личных и публичных привычек.
- Просмотр публичных привычек без авторизации.
- Валидация параметров привычек.
- Поддержка приятных привычек и связанных привычек.
- Пагинация списков привычек.
- Автоматическая проверка привычек через Celery.
- Периодический запуск задач через Celery Beat.
- OpenAPI/Swagger-документация.
- Тестирование API и бизнес-логики.

## Технологический стек

| Категория | Технологии |
|---|---|
| Язык программирования | Python 3.12 |
| Backend | Django 6, Django REST Framework |
| Аутентификация | Simple JWT |
| База данных | PostgreSQL 17 |
| Очереди и фоновые задачи | Celery, Celery Beat |
| Брокер сообщений | Redis 7 |
| API-документация | drf-spectacular |
| Контейнеризация | Docker, Docker Compose |
| Веб-сервер | Gunicorn, Nginx |
| CI/CD | GitHub Actions |
| Проверка кода | Black, isort, Flake8, mypy |
| Тестирование | Django Test Framework |

## Структура проекта

```text
HabitTracker/
├── .github/
│   └── workflows/
│       └── ci.yml
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── celery.py
│   └── ...
├── habits/
│   ├── migrations/
│   ├── models.py
│   ├── serializers.py
│   ├── tasks.py
│   ├── urls.py
│   ├── views.py
│   └── tests.py
├── users/
│   ├── migrations/
│   ├── models.py
│   ├── serializers.py
│   ├── urls.py
│   ├── views.py
│   └── tests.py
├── nginx/
│   └── default.conf
├── .dockerignore
├── .env.template
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── docker-compose.prod.yml
├── requirements.txt
├── requirements-dev.txt
└── manage.py
```

---

## Настройка окружения

Для локальной разработки с использованием Docker необходимы:

- Git;
- Docker;
- Docker Compose.

Клонирование репозитория:

```bash
git clone https://github.com/Linad43/HabitTracker.git
cd HabitTracker
```

Создание файла переменных окружения:

```bash
cp .env.template .env
```

Откройте `.env` и при необходимости измените значения:

```env
SECRET_KEY=replace-with-a-long-random-secret
DEBUG=False
ALLOWED_HOSTS=localhost,127.0.0.1

POSTGRES_DB=habittracker
POSTGRES_USER=habittracker
POSTGRES_PASSWORD=replace-with-a-strong-password

CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/0
```

Назначение переменных:

| Переменная | Назначение |
|---|---|
| `SECRET_KEY` | Секретный ключ Django |
| `DEBUG` | Режим отладки |
| `ALLOWED_HOSTS` | Разрешённые домены и IP-адреса |
| `POSTGRES_DB` | Название базы данных |
| `POSTGRES_USER` | Пользователь PostgreSQL |
| `POSTGRES_PASSWORD` | Пароль PostgreSQL |
| `CELERY_BROKER_URL` | Адрес брокера сообщений Celery |
| `CELERY_RESULT_BACKEND` | Хранилище результатов задач Celery |

**Важно:** не добавляйте `.env` в Git. Для production используйте отдельные секретные значения.

---

## Локальный запуск через Docker Compose

Для запуска всего проекта достаточно одной команды:

```bash
docker compose up --build -d
```

Docker Compose автоматически:

1. Соберёт Docker-образ приложения.
2. Запустит PostgreSQL.
3. Запустит Redis.
4. Дождётся готовности базы данных и Redis.
5. Применит миграции Django.
6. Соберёт статические файлы.
7. Запустит Gunicorn.
8. Запустит Celery Worker и Celery Beat.
9. Запустит Nginx.

После запуска приложение доступно по адресу:

```text
http://localhost/
```

Документация API:

```text
http://localhost/api/docs/
```

OpenAPI-схема:

```text
http://localhost/api/schema/
```

Административная панель:

```text
http://localhost/admin/
```

### Создание администратора

```bash
docker compose exec web python manage.py createsuperuser
```

### Проверка состояния контейнеров

```bash
docker compose ps
```

---

## Управление контейнерами

Остановить контейнеры:

```bash
docker compose stop
```

Запустить остановленные контейнеры:

```bash
docker compose start
```

Остановить и удалить контейнеры:

```bash
docker compose down
```

Посмотреть логи всех сервисов:

```bash
docker compose logs -f
```

Посмотреть логи Django:

```bash
docker compose logs -f web
```

Посмотреть логи Celery Worker:

```bash
docker compose logs -f celery_worker
```

Пересобрать и обновить контейнеры:

```bash
docker compose up --build -d
```

Для полного удаления контейнеров вместе с данными PostgreSQL можно использовать:

```bash
docker compose down -v
```

**Внимание:** команда `down -v` удаляет тома Docker, в том числе данные базы PostgreSQL. Не используйте её, если необходимо сохранить данные.

---

## API

Основной API расположен по адресу:

```text
/api/
```

### Пользователи

Регистрация:

```http
POST /api/users/register/
```

Пример запроса:

```json
{
    "username": "user",
    "email": "user@example.com",
    "password": "strong-password"
}
```

Получение текущего пользователя:

```http
GET /api/users/me/
```

Требуется JWT-токен.

### JWT-аутентификация

Получение токена:

```http
POST /api/token/
```

Пример запроса:

```json
{
    "email": "user@example.com",
    "password": "strong-password"
}
```

Обновление токена:

```http
POST /api/token/refresh/
```

Для авторизованных запросов используется заголовок:

```http
Authorization: Bearer <access_token>
```

### Привычки

Базовый URL:

```text
/api/habits/
```

Получение своих привычек:

```http
GET /api/habits/
```

Создание привычки:

```http
POST /api/habits/
```

Пример запроса:

```json
{
    "place": "Дома",
    "time": "08:00:00",
    "action": "Выпить стакан воды",
    "is_pleasant": false,
    "related_habit": null,
    "periodicity": 1,
    "reward": "",
    "duration": 30,
    "is_public": true
}
```

Получение конкретной привычки:

```http
GET /api/habits/<id>/
```

Изменение привычки:

```http
PUT /api/habits/<id>/
PATCH /api/habits/<id>/
```

Удаление привычки:

```http
DELETE /api/habits/<id>/
```

### Публичные привычки

Получение публичных привычек:

```http
GET /api/habits/public/
```

Авторизация для этого endpoint не требуется.

---

## Модель привычки и валидация

Основные поля модели `Habit`:

| Поле | Тип |