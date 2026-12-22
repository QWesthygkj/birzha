# Биржа труда

Учебный проект (ЮФУ, ИКТИБ, 09.03.04 «Программная инженерия»).

Веб-приложение для поиска работы и вакансий: соискатели, работодатели, компании, вакансии, резюме, отклики, чат, отзывы, блог, аналитика.

## Стек
- PostgreSQL 18 (схема birzha: 18 таблиц, 6 ENUM, триггеры, функции, 5 представлений, роли)
- Python 3.11, Django 5.2 (ORM managed=False, REST API, JWT, CORS)
- HTML5/CSS3/JavaScript SPA-прототип (frontend/v.html), частичная интеграция с API

## Структура
- sql/birzha_postgresql.sql — DDL, функции, триггеры, представления, роли, демо-данные
- django_backend/ — Django-проект (birzha_project, приложение api)
- frontend/v.html — интерфейсный прототип

## Запуск
1. Создать БД и выполнить SQL:
   createdb -U postgres birzha_db
   psql -U postgres -d birzha_db -f sql/birzha_postgresql.sql
2. Установить зависимости:
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
3. Запустить Django:
   cd django_backend
   python manage.py runserver 5000
4. Открыть frontend/v.html в браузере.

## Демо-аккаунты
- Соискатель: artem@mail.ru / 123456
- Работодатель: ivanov@technosoft.ru / 123456
- Администратор: admin@birzha.ru / admin123

## Ограничение
Интерфейс интегрирован с Django API частично (авторизация, список вакансий, отклик). Остальные модули прототипа работают на localStorage.
