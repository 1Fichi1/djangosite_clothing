# Интернет-магазин одежды на Django

Полнофункциональный интернет-магазин одежды, созданный на Django с использованием PostgreSQL.

## Возможности

- 🛍️ **Каталог товаров** с фильтрацией и поиском
- 🛒 **Корзина покупок** с возможностью изменения количества
- 📦 **Система заказов** с отслеживанием статуса
- 👤 **Регистрация и авторизация** пользователей
- ⭐ **Система отзывов** и рейтингов
- 📱 **Адаптивный дизайн** для всех устройств
- 🎨 **Современный UI** с Bootstrap 5
- 🔧 **Админ-панель** для управления товарами

## Технологии

- **Backend**: Django 5.2.6, Python
- **База данных**: PostgreSQL
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Иконки**: Font Awesome
- **Обработка изображений**: Pillow

## Установка и запуск

### 1. Клонирование репозитория
```bash
git clone <repository-url>
cd clothing_store
```

### 2. Создание виртуального окружения
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

### 3. Установка зависимостей
```bash
pip install -r requirements.txt
```

### 4. Настройка базы данных

Проект настроен на использование PostgreSQL. Убедитесь, что PostgreSQL установлен и запущен.

Создайте базу данных:
```sql
CREATE DATABASE clothing_db;
CREATE USER postgres WITH PASSWORD '1';
GRANT ALL PRIVILEGES ON DATABASE clothing_db TO postgres;
```

Или измените настройки подключения в `settings.py` под вашу конфигурацию PostgreSQL.

### 5. Настройка переменных окружения

Создайте файл `.env` в корне проекта:
```env
SECRET_KEY=your-secret-key-here
DEBUG=True
DATABASE_NAME=clothing_db
DATABASE_USER=postgres
DATABASE_PASSWORD=1
DATABASE_HOST=localhost
DATABASE_PORT=5432
```

### 6. Применение миграций
```bash
python manage.py makemigrations
python manage.py migrate
```

### 7. Создание тестовых данных (опционально)
```bash
python manage.py populate_data
```

### 8. Создание суперпользователя
```bash
python manage.py createsuperuser
```
Или используйте уже созданного пользователя:
- Логин: `admin`
- Пароль: `admin123`

### 9. Запуск сервера разработки
```bash
python manage.py runserver
```

Откройте браузер и перейдите по адресу: http://127.0.0.1:8000/

### 10. Тестовые данные

После выполнения команды `populate_data` будут созданы:
- 5 категорий товаров
- 8 товаров с различными вариантами
- Тестовый пользователь: `testuser` (пароль: `testpass123`)
- Суперпользователь: `admin` (пароль: `admin123`)

## Структура проекта

```
clothing_store/
├── clothing_store/          # Основные настройки проекта
│   ├── settings.py         # Настройки Django
│   ├── urls.py            # Главные URL маршруты
│   └── wsgi.py            # WSGI конфигурация
├── shop/                   # Основное приложение
│   ├── models.py          # Модели базы данных
│   ├── views.py           # Представления (views)
│   ├── urls.py            # URL маршруты приложения
│   ├── forms.py           # Формы
│   ├── admin.py           # Админ-панель
│   ├── templates/         # HTML шаблоны
│   └── static/           # Статические файлы (CSS, JS)
├── manage.py              # Управляющий скрипт Django
└── requirements.txt       # Зависимости проекта
```

## Модели данных

- **User** - Пользователи системы
- **UserProfile** - Профили пользователей
- **Category** - Категории товаров
- **Product** - Товары
- **ProductVariant** - Варианты товаров (размер, цвет)
- **ShoppingCart** - Корзина покупок
- **Order** - Заказы
- **OrderItem** - Элементы заказов
- **Payment** - Платежи
- **ShippingAddress** - Адреса доставки
- **ProductReview** - Отзывы на товары
- **Discount** - Скидки
- **OrderDetails** - Дополнительная информация о заказах

## Основные страницы

- `/` - Главная страница
- `/products/` - Каталог товаров
- `/product/<id>/` - Детальная страница товара
- `/cart/` - Корзина покупок
- `/checkout/` - Оформление заказа
- `/orders/` - История заказов
- `/register/` - Регистрация
- `/login/` - Вход в систему
- `/profile/` - Профиль пользователя
- `/admin/` - Админ-панель

## Админ-панель

Доступна по адресу `/admin/` после создания суперпользователя.

Возможности:
- Управление товарами и категориями
- Просмотр и управление заказами
- Управление пользователями
- Настройка скидок
- Просмотр отзывов

## Развертывание в продакшене

### 1. Настройка для продакшена

В `settings.py` измените:
```python
DEBUG = False
ALLOWED_HOSTS = ['your-domain.com']
```

### 2. Сбор статических файлов
```bash
python manage.py collectstatic
```

### 3. Использование с Gunicorn
```bash
gunicorn clothing_store.wsgi:application
```

## Лицензия

Этот проект создан в образовательных целях.

## Поддержка

Если у вас возникли вопросы или проблемы, создайте issue в репозитории проекта.
