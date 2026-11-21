# HabitTracker

REST API для управления полезными привычками.

Проект разработан на Django REST Framework и предоставляет API для регистрации пользователей, авторизации, создания и управления привычками, просмотра публичных привычек и автоматической проверки привычек через Celery.

## Содержание

- [Возможности](#возможности)
- [Стек технологий](#стек-технологий)
- [Структура проекта](#структура-проекта)
- [Установка](#установка)
- [Настройка переменных окружения](#настройка-переменных-окружения)
- [Запуск проекта](#запуск-проекта)
- [Celery и Redis](#celery-и-redis)
- [API](#api)
- [Аутентификация](#аутентификация)
- [Пагинация](#пагинация)
- [Документация API](#документация-api)
- [Тестирование](#тестирование)
- [Проверка качества кода](#проверка-качества-кода)

---

## Возможности

- Регистрация пользователей.
- JWT-аутентификация.
- Получение информации о текущем пользователе.
- Создание, просмотр, изменение и удаление привычек.
- Привязка привычки к пользователю.
- Разделение личных и публичных привычек.
- Просмотр публичных привычек без авторизации.
- Валидация параметров привычки.
- Ограничение периодичности привычки от 1 до 7 дней.
- Ограничение времени выполнения привычки до 120 секунд.
- Поддержка приятных привычек и связанных привычек.
- Пагинация списков привычек.
- Автоматическая проверка привычек через Celery.
- Периодический запуск задач через Celery Beat.
- CORS для взаимодействия с frontend-приложением.
- OpenAPI/Swagger-документация.
- Тестирование API и бизнес-логики.

---

## Стек технологий

- **Python 3.12**
- **Django 6**
- **Django REST Framework**
- **Simple JWT**
- **django-filter**
- **django-cors-headers**
- **Celery**
- **Redis**
- **django-celery-beat**
- **drf-spectacular**
- **SQLite** — база данных по умолчанию
- **pytest/unittest-compatible Django Test Framework**
- **coverage**
- **Black**
- **isort**
- **Flake8**
- **mypy**

---

## Структура проекта

```text
HabitTracker/
├── manage.py
├── .env
├── .env.template
├── .gitignore
├── db.sqlite3
│
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── celery.py
│   └── ...
│
├── users/
│   ├── migrations/
│   ├── admin.py
│   ├── models.py
│   ├── serializers.py
│   ├── urls.py
│   ├── views.py
│   └── tests.py
│
└── habits/
    ├── migrations/
    ├── models.py
    ├── serializers.py
    ├── tasks.py
    ├── urls.py
    ├── views.py
    └── tests.py
```

---

## Установка

### 1. Клонирование проекта

```bash
git clone <URL_РЕПОЗИТОРИЯ>
cd HabitTracker
```

### 2. Создание виртуального окружения

```bash
python3 -m venv .venv
```

### 3. Активация виртуального окружения

Linux/macOS:

```bash
source .venv/bin/activate
```

Windows:

```powershell
.venv\Scripts\activate
```

### 4. Установка зависимостей

Если в проекте используется `requirements.txt`:

```bash
pip install -r requirements.txt
```

---

## Настройка переменных окружения

Создайте файл `.env` в корне проекта.

Пример:

```env
SECRET_KEY=django-insecure-change-me
DEBUG=True

CELERY_BROKER_URL=redis://127.0.0.1:6379/0
CELERY_RESULT_BACKEND=redis://127.0.0.1:6379/0
```

Также в проекте находится `.env.template`, содержащий список необходимых переменных окружения без конкретных значений.

Файл `.env` не должен добавляться в Git.

---

## Миграции

Перед первым запуском примените миграции:

```bash
python3 manage.py migrate
```

Создать новые миграции после изменения моделей:

```bash
python3 manage.py makemigrations
```

Применить миграции:

```bash
python3 manage.py migrate
```

---

## Создание администратора

Для создания пользователя администратора:

```bash
python3 manage.py createsuperuser
```

После этого административная панель доступна по адресу:

```text
http://127.0.0.1:8000/admin/
```

---

# Запуск проекта

Запустить Django:

```bash
python3 manage.py runserver
```

После запуска API будет доступно по адресу:

```text
http://127.0.0.1:8000/
```

---

# Celery и Redis

Для работы фоновых задач используется связка:

```text
Django → Celery → Redis
```

Redis используется как брокер сообщений и backend результатов Celery.

## Запуск Redis

Убедитесь, что Redis запущен.

Проверить соединение:

```bash
redis-cli ping
```

Ожидаемый результат:

```text
PONG
```

## Запуск Celery Worker

В отдельном терминале:

```bash
celery -A config worker -l info
```

## Запуск Celery Beat

В ещё одном терминале:

```bash
celery -A config beat -l info
```

Celery Beat запускает периодическую проверку привычек.

В проекте настроена задача:

```text
habits.tasks.check_habits
```

которая запускается каждые 60 секунд.

---

# API

Основной API расположен по адресу:

```text
/api/
```

## Пользователи

### Регистрация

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

### Получение текущего пользователя

```http
GET /api/users/me/
```

Требуется JWT-токен.

---

## JWT-аутентификация

### Получение токена

```http
POST /api/token/
```

Пример:

```json
{
    "email": "user@example.com",
    "password": "strong-password"
}
```

Ответ содержит:

```json
{
    "refresh": "...",
    "access": "..."
}
```

Полученный `access` используется для авторизованных запросов.

Заголовок:

```http
Authorization: Bearer <access_token>
```

### Обновление токена

```http
POST /api/token/refresh/
```

---

# Привычки

Базовый URL:

```text
/api/habits/
```

## Получение своих привычек

```http
GET /api/habits/
```

Возвращаются привычки текущего авторизованного пользователя.

## Создание привычки

```http
POST /api/habits/
```

Пример:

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

Пользователь автоматически устанавливается из JWT-токена.

Поле `user` передавать при создании не требуется.

## Получение конкретной привычки

```http
GET /api/habits/<id>/
```

Пользователь может получить свою привычку.

Также доступны публичные привычки.

## Изменение привычки

```http
PUT /api/habits/<id>/
```

или:

```http
PATCH /api/habits/<id>/
```

## Удаление привычки

```http
DELETE /api/habits/<id>/
```

Удалять можно только собственные привычки.

---

# Публичные привычки

Для просмотра публичных привычек используется:

```http
GET /api/habits/public/
```

Авторизация для этого endpoint не требуется.

Возвращаются только привычки, у которых:

```text
is_public = true
```

Endpoint поддерживает пагинацию.

---

# Модель привычки

Основные поля модели `Habit`:

| Поле | Тип | Описание |
|---|---|---|
| `id` | Integer | Идентификатор |
| `user` | ForeignKey | Владелец привычки |
| `place` | CharField | Место выполнения |
| `time` | TimeField | Время выполнения |
| `action` | CharField | Действие |
| `is_pleasant` | BooleanField | Является ли привычка приятной |
| `related_habit` | ForeignKey | Связанная привычка |
| `periodicity` | Integer | Периодичность в днях |
| `reward` | CharField | Вознаграждение |
| `duration` | Integer | Время выполнения в секундах |
| `is_public` | BooleanField | Доступна ли привычка публично |

---

# Валидация привычек

В проекте реализованы следующие ограничения.

### Периодичность

Периодичность должна находиться в диапазоне:

```text
1–7 дней
```

### Продолжительность

Время выполнения не может превышать:

```text
120 секунд
```

### Приятная привычка

Приятная привычка не может одновременно иметь:

- связанную привычку;
- вознаграждение.

### Связанная привычка

Если указана связанная привычка, она должна быть приятной.

### Связанная привычка и вознаграждение

Нельзя одновременно указывать:

```text
related_habit
```

и

```text
reward
```

---

# Пагинация

Для списков используется:

```text
LimitOffsetPagination
```

Размер страницы по умолчанию:

```text
5
```

Пример:

```http
GET /api/habits/?limit=5&offset=0
```

Ответ имеет структуру:

```json
{
    "count": 10,
    "next": "...",
    "previous": null,
    "results": [
        ...
    ]
}
```

Где:

- `count` — общее количество объектов;
- `next` — ссылка на следующую страницу;
- `previous` — ссылка на предыдущую страницу;
- `results` — объекты текущей страницы.

---

# Документация API

Проект использует `drf-spectacular` для генерации OpenAPI-схемы.

## Swagger UI

После запуска проекта:

```text
http://127.0.0.1:8000/api/docs/
```

Swagger позволяет просматривать endpoints и отправлять запросы непосредственно из браузера.

## OpenAPI schema

```text
http://127.0.0.1:8000/api/schema/
```

---

# Тестирование

Запустить все тесты:

```bash
python3 manage.py test
```

Текущий результат проекта:

```text
Ran 15 tests

OK
```

## Покрытие кода

Для запуска тестов с измерением покрытия:

```bash
coverage run manage.py test
```

Посмотреть результат:

```bash
coverage report
```

Текущее покрытие проекта:

```text
96%
```

Это превышает требование в 80%.

---

# Проверка качества кода

## Black

Проверка/форматирование:

```bash
black ./config/
black ./habits/
black ./users/
black ./manage.py
```

## isort

Сортировка импортов:

```bash
isort ./config/
isort ./habits/
isort ./users/
isort ./manage.py
```

## Flake8

Проверка PEP8:

```bash
flake8 ./config/
flake8 ./habits/
flake8 ./users/
flake8 ./manage.py
```

## mypy

Проверка типов:

```bash
python3 -m mypy ./config/
python3 -m mypy ./habits/
python3 -m mypy ./users/
python3 -m mypy ./manage.py
```

---

# Запуск проекта в режиме разработки

Для полноценной работы проекта необходимо запустить несколько компонентов.

### Терминал 1 — Django

```bash
source .venv/bin/activate
python3 manage.py runserver
```

### Терминал 2 — Celery Worker

```bash
source .venv/bin/activate
celery -A config worker -l info
```

### Терминал 3 — Celery Beat

```bash
source .venv/bin/activate
celery -A config beat -l info
```

### Redis

Redis должен быть запущен отдельно.

Проверка:

```bash
redis-cli ping
```

Ожидаемый результат:

```text
PONG
```

---

# Авторизация и права доступа

По умолчанию API требует авторизации:

```python
IsAuthenticated
```

Исключения:

- регистрация пользователя;
- просмотр публичных привычек.

Пользователь может управлять только собственными привычками.

Публичные привычки доступны для просмотра другим пользователям.

---

# Переменные окружения

Используемые переменные:

| Переменная | Назначение |
|---|---|
| `SECRET_KEY` | Секретный ключ Django |
| `DEBUG` | Режим отладки |
| `CELERY_BROKER_URL` | Адрес Redis для Celery |
| `CELERY_RESULT_BACKEND` | Backend результатов Celery |

Пример:

```env
SECRET_KEY=django-insecure-change-me
DEBUG=True
CELERY_BROKER_URL=redis://127.0.0.1:6379/0
CELERY_RESULT_BACKEND=redis://127.0.0.1:6379/0
```

---

# Лицензия

Учебный проект.