# Pixel Art Coloring Game — Telegram Mini App

MVP Telegram Mini App для игры "Раскраска по номерам" с автоматической генерацией уровней из фотографий.
---

## 📚 Документация

**Начните здесь:** 🚀 **[START.md](START.md)** - Быстрый старт за 5 минут

**Полная навигация:** 📖 **[DOCS.md](DOCS.md)** - Все документы проекта

### Основные гайды

- 🚀 **[START.md](START.md)** - Быстрый старт за 5 минут
- 📖 **[QUICKSTART.md](QUICKSTART.md)** - Подробный пошаговый гайд
- ⚙️ **[SETUP.md](SETUP.md)** - Полная инструкция по разработке и деплою
- ☁️ **[CLOUDFLARE.md](CLOUDFLARE.md)** - Настройка HTTPS туннелей для Telegram
- � **[MIGRATION.md](MIGRATION.md)** - Упрощенная конфигурация (.env 7 переменных)
- �🐳 **[DOCKER_COMMANDS.md](DOCKER_COMMANDS.md)** - Справочник Docker команд

---
## Архитектура

```
Telegram Bot (aiogram)
        ↓
Telegram Mini App (Next.js)
        ↓
FastAPI Backend (WebSockets)
        ↓
Redis
```

## Технологии

- **Backend**: FastAPI, Python 3.11, WebSockets, Redis
- **Frontend**: Next.js 14, React, TypeScript, Telegram Mini App SDK
- **Bot**: aiogram 3.x
- **Image Processing**: Pillow, numpy, scikit-learn

## 🚀 Быстрый старт

### 1. Настройка окружения

```bash
cp .env.example .env
# Отредактируйте .env - всего 3 переменные:
# TELEGRAM_BOT_TOKEN=...
# ADMIN_TELEGRAM_IDS=...
# WEB_APP_URL=... (обновите после Cloudflare Tunnel)
```

### 2. Запуск через Docker Compose

```bash
docker-compose up -d
```

Сервисы будут доступны:
- **Backend API**: http://localhost:8000
- **Frontend**: http://localhost:3000  
- **Redis**: localhost:6379

### 3. Настройка Cloudflare Tunnel для Telegram

⚠️ **Важно**: Telegram Mini App требует HTTPS. Используйте Cloudflare Tunnel для локальной разработки.

```bash
# Установка
npm install -g cloudflared

# Терминал 1 - Frontend
cloudflared tunnel --url http://localhost:3000

# Терминал 2 - Backend
cloudflared tunnel --url http://localhost:8000
```

Обновите `.env` с полученными HTTPS URL и перезапустите:
```bash
docker-compose restart
```

**Подробная инструкция**: см. [SETUP.md](SETUP.md)

## Функциональность

### Для пользователей
- Запуск Mini App через `/start` в боте
- Выбор доступных уровней
- Раскрашивание пикселей по номерам
- Отслеживание прогресса
- Завершение уровня с анимацией

### Для админов
- Загрузка фото в бота
- Выбор размера сетки (16×16, 32×32, 48×48, 64×64)
- Автоматическая генерация уровня:
  - Предобработка (обрезка, нормализация)
  - Пикселизация
  - Квантизация цветов (k-means)
  - Генерация палитры и JSON-определения

## 🏗️ Архитектура

```text
Telegram Bot (aiogram)
        ↓
Telegram Mini App (Next.js)
        ↓
FastAPI Backend (WebSockets)
        ↓
Redis
```

**Принцип**: Backend - единственный источник истины. Frontend - тонкий слой отображения.

## 🛠️ Технологии

- **Backend**: FastAPI, Python 3.11, WebSockets, Redis
- **Frontend**: Next.js 14, React, TypeScript, Telegram Mini App SDK
- **Bot**: aiogram 3.x
- **Image Processing**: Pillow, numpy, scikit-learn (k-means clustering)
- **Infrastructure**: Docker, Docker Compose, Cloudflare Tunnel

## 📡 API Endpoints

### WebSocket

- `GET /ws/{user_id}` - WebSocket соединение для игровой сессии

### REST API

- `POST /api/admin/generate-level` - Генерация уровня из фото (только админы)
- `GET /api/levels` - Список доступных уровней
- `GET /api/levels/{level_id}` - Получить конкретный уровень

## WebSocket Message Protocol

### Client → Server
```json
{
  "type": "paint_pixel",
  "payload": {
    "pixel_id": 25,
    "color_number": 2
  }
}
```

### Server → Client
```json
{
  "type": "pixel_art_state",
  "payload": {
    "image_id": "cat_01",
    "width": 16,
    "height": 16,
    "pixels": [...],
    "palette": {...}
  }
}
```

## Структура проекта

```
PixelArtGame/
├── backend/
│   ├── api/              # WebSocket и REST endpoints
│   ├── services/
│   │   ├── pixel_art/    # Игровая логика
│   │   └── image_processor/  # Генерация уровней
│   ├── models/           # Pydantic схемы
│   ├── images/           # JSON-определения уровней
│   ├── redis_client.py
│   └── main.py
├── frontend/
│   ├── app/              # Next.js App Router
│   ├── components/
│   │   ├── PixelGrid/
│   │   ├── ColorPalette/
│   │   └── LevelSelector/
│   └── hooks/
│       └── useWebSocket/
├── bot/
│   ├── handlers/
│   │   ├── admin.py
│   │   └── start.py
│   └── main.py
└── docker-compose.yml
```

## Лицензия

MIT
