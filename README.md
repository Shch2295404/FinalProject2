# Flower Delivery

Django-приложение для онлайн-продажи цветов с корзиной, оформлением заказов, адресной книгой и уведомлениями в Telegram.

## Быстрый старт

### 1. Клонирование репозитория

```bash
git clone https://github.com/your-username/FinalProject.git
cd FinalProject
```

### 2. Создание виртуального окружения

```bash
python3 -m venv .venv
source .venv/bin/activate  # Linux/macOS
# или
.venv\Scripts\activate  # Windows
```

### 3. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 4. Настройка конфигурации

Скопируйте файл-пример и заполните своими данными:

```bash
cp config.example.json config.json
```

Отредактируйте `config.json`:

```json
{
  "secret_key": "ваш-секретный-ключ-django",
  "debug": true,
  "allowed_hosts": ["localhost", "127.0.0.1"],
  "telegram_token": "токен-вашего-telegram-бота",
  "webhook_url": "https://ваш-домен.com",
  "my_chat_id": "ваш-личный-chat-id",
  "chat_id": "chat-id-для-уведомлений",
  "exclude_files_and_dirs": ["config.json", ".git", "venv"],
  "dadata_token": "токен-dadata-api"
}
```

**Где получить токены:**
- `secret_key` — сгенерировать: `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`
- `telegram_token` — получить у [@BotFather](https://t.me/BotFather)
- `chat_id` — отправить сообщение боту и получить через `https://api.telegram.org/bot<TOKEN>/getUpdates`
- `dadata_token` — зарегистрироваться на [dadata.ru](https://dadata.ru/)

### 5. Применение миграций

```bash
python manage.py makemigrations users orders fileviewer
python manage.py migrate
```

### 6. Создание суперпользователя

```bash
python manage.py createsuperuser
```

### 7. Запуск сервера разработки

```bash
python manage.py runserver
```

Приложение доступно по адресу: http://127.0.0.1:8000/

---

## Структура проекта

```
FinalProject/
├── flower_delivery/          # Django-ядро: настройки, URL, wsgi
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── orders/                   # Каталог, корзина, заказы, Telegram-уведомления
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   ├── bot.py                # Telegram-бот (aiogram)
│   └── bot_utils.py          # Уведомления в Telegram
├── users/                    # Пользователи, адреса, регистрация
│   ├── models.py
│   ├── views.py
│   └── forms.py
├── fileviewer/               # Браузер файлов (только для авторизованных)
│   └── views.py
├── templates/                # Django templates (HTML)
├── static/                   # CSS/JS/изображения
├── media/products/           # Загружаемые фото товаров
├── config.example.json       # Пример конфигурации
├── requirements.txt          # Python-зависимости
└── manage.py
```

---

## Функциональные блоки

### 1. Каталог и корзина (orders)
- CRUD товаров и категорий
- Корзина для гостей и авторизованных пользователей
- Оформление и отмена заказов
- Уведомления о заказах в Telegram

### 2. Пользователи и адреса (users)
- Регистрация и авторизация
- Кастомная модель CustomUser с ролями (Admin, Manager, User)
- Валидация адресов через DaData API
- Выбор адреса по умолчанию

### 3. Telegram-бот (orders/bot.py)
- Уведомления о новых заказах
- Команды: `/sales_report`, `/user_activity`, `/product_popularity`, `/order_status_report`

### 4. Административный интерфейс
- Управление товарами и категориями (для менеджеров)
- Управление заказами и статусами
- Стандартная Django admin-панель: http://127.0.0.1:8000/admin/

---

## Команды

```bash
# Запуск сервера разработки
python manage.py runserver

# Запуск тестов
python manage.py test
python manage.py test orders  # только тесты orders

# Создание миграций
python manage.py makemigrations

# Применение миграций
python manage.py migrate

# Сбор статики (для production)
python manage.py collectstatic

# Запуск Telegram-бота
python orders/bot.py
```

---

## Конфигурация

Все секреты хранятся в `config.json` (не коммитится в репозиторий):

| Параметр | Описание |
|----------|----------|
| `secret_key` | Секретный ключ Django |
| `debug` | Режим отладки (true/false) |
| `allowed_hosts` | Разрешенные хосты |
| `telegram_token` | Токен Telegram-бота |
| `chat_id` | ID чата для уведомлений |
| `dadata_token` | Токен DaData API |
| `exclude_files_and_dirs` | Исключения для fileviewer |

---

## Технологии

- **Backend:** Django 5.0, Django REST Framework
- **Database:** SQLite (по умолчанию), PostgreSQL (для production)
- **Telegram:** aiogram 3.10
- **Валидация адресов:** DaData API
- **Frontend:** Django Templates, CSS, JavaScript

---

## Production (Gunicorn + Nginx)

```bash
# Установка Gunicorn
pip install gunicorn

# Запуск
gunicorn flower_delivery.wsgi:application --bind 0.0.0.0:8000
```

---

## Лицензия

MIT License
