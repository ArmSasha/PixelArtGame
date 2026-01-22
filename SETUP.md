# Pixel Art Coloring Game - Инструкция по запуску

## Быстрый старт (рекомендуется)

### 1. Настройка окружения

Создайте файл `.env` в корне проекта на основе `.env.example`:

```bash
cp .env.example .env
```

**Важно**: Заполните обязательные переменные:
- `TELEGRAM_BOT_TOKEN` - токен бота от @BotFather
- `ADMIN_TELEGRAM_IDS` - ваш Telegram user ID (узнайте у @userinfobot)

### 2. Запуск через Docker Compose

```bash
# Запустить все сервисы (Redis, Backend, Bot, Frontend)
docker-compose up -d

# Просмотр логов всех сервисов
docker-compose logs -f

# Просмотр логов конкретного сервиса
docker-compose logs -f backend
docker-compose logs -f bot
docker-compose logs -f frontend

# Остановка всех сервисов
docker-compose down
```

Сервисы будут доступны:
- 🎨 **Frontend**: http://localhost:3000
- 🚀 **Backend API**: http://localhost:8000
- 📊 **Backend Docs**: http://localhost:8000/docs
- 🗄️ **Redis**: localhost:6379

### 3. Проверка работоспособности

1. **Backend** - откройте http://localhost:8000
   - Должен вернуть `{"message": "Pixel Art Game API", "version": "1.0.0"}`

2. **Frontend** - откройте http://localhost:3000
   - Должна открыться главная страница (но без данных Telegram)

3. **Bot** - отправьте `/start` вашему боту в Telegram
   - Должна появиться кнопка "🎨 Открыть игру"

---

## Разработка Telegram Mini App (HTTPS обязателен!)

⚠️ **Важно**: Telegram требует **HTTPS** для Web App. Для локальной разработки используйте **Cloudflare Tunnel**.

### Установка Cloudflare Tunnel

```bash
# Windows (PowerShell)
npm install -g cloudflared

# macOS/Linux
brew install cloudflare/cloudflare/cloudflared
# или скачайте с https://github.com/cloudflare/cloudflared/releases
```

### Запуск туннелей для разработки

**Терминал 1 - Frontend туннель:**
```bash
cloudflared tunnel --url http://localhost:3000
```

Вы получите URL вида: `https://abc-def-ghi.trycloudflare.com`

**Терминал 2 - Backend туннель:**
```bash
cloudflared tunnel --url http://localhost:8000
```

Вы получите URL вида: `https://xyz-uvw-rst.trycloudflare.com`

### Обновление .env с туннелями

Откройте `.env` и обновите:

```env
# Frontend URL (для бота)
WEB_APP_URL=https://abc-def-ghi.trycloudflare.com
MINI_APP_URL=https://abc-def-ghi.trycloudflare.com

# Backend URLs (для frontend)
NEXT_PUBLIC_BACKEND_WS_URL=wss://xyz-uvw-rst.trycloudflare.com/ws
NEXT_PUBLIC_BACKEND_API_URL=https://xyz-uvw-rst.trycloudflare.com/api
```

### Перезапуск сервисов с новыми URL

```bash
# Остановить
docker-compose down

# Запустить с обновленными переменными
docker-compose up -d

# Проверить логи бота
docker-compose logs -f bot
```

### Тестирование в Telegram

1. Откройте вашего бота в Telegram
2. Отправьте `/start`
3. Нажмите "🎨 Открыть игру"
4. Mini App откроется через Cloudflare Tunnel
5. Выберите уровень и начните раскрашивать!

---

## Разработка без Docker (ручной запуск)

### Установка зависимостей

**Backend:**
```bash
cd backend
python -m venv venv
.\venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
```

**Bot:**
```bash
cd bot
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

**Frontend:**
```bash
cd frontend
npm install
```

### Запуск Redis

```bash
docker run -d -p 6379:6379 --name pixelart-redis redis:7-alpine
```

### Запуск сервисов вручную

**Терминал 1 - Backend:**
```bash
cd backend
.\venv\Scripts\activate
python main.py
# или: uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Терминал 2 - Bot:**
```bash
cd bot
.\venv\Scripts\activate
python main.py
```

**Терминал 3 - Frontend:**
```bash
cd frontend
npm run dev
```

**Терминал 4 - Frontend Tunnel:**
```bash
cloudflared tunnel --url http://localhost:3000
```

**Терминал 5 - Backend Tunnel:**
```bash
cloudflared tunnel --url http://localhost:8000
```

---

## Admin функции

### Создание нового уровня из фото

1. Убедитесь, что ваш Telegram ID указан в `ADMIN_TELEGRAM_IDS` в `.env`
2. Отправьте любое фото боту в Telegram
3. Выберите размер сетки:
   - 16×16 - легкий уровень
   - 32×32 - средний уровень
   - 48×48 - сложный уровень
   - 64×64 - очень сложный уровень
4. Дождитесь обработки (5-10 секунд)
5. Бот пришлет подтверждение с деталями уровня
6. Новый уровень автоматически появится у пользователей

### Команда /admin

```bash
/admin - показать админ-панель
```

---

## Структура проекта

```
PixelArtGame/
├── backend/              # FastAPI + WebSockets + Redis
│   ├── api/             # (будущие REST endpoints)
│   ├── services/
│   │   ├── pixel_art/   # Игровая логика (валидация, прогресс)
│   │   ├── image_processor/  # AI-генератор уровней
│   │   └── image_loader.py   # Загрузка JSON уровней
│   ├── models/          # Pydantic схемы
│   ├── images/          # JSON-определения уровней
│   │   └── smiley_01.json   # Тестовый уровень
│   ├── main.py          # WebSocket endpoints
│   └── redis_client.py  # Redis подключение
├── bot/                 # aiogram Telegram bot
│   ├── handlers/
│   │   ├── start.py    # Команда /start
│   │   └── admin.py    # Загрузка фото, генерация уровней
│   ├── config.py       # Конфигурация
│   └── main.py         # Entry point
├── frontend/            # Next.js Telegram Mini App
│   ├── app/            # Next.js app router
│   │   ├── page.tsx    # Главная страница с игрой
│   │   └── layout.tsx
│   ├── components/
│   │   ├── PixelGrid.tsx      # Сетка с пикселями
│   │   ├── ColorPalette.tsx   # Палитра цветов + ластик
│   │   └── LevelSelector.tsx  # Выбор уровня
│   └── hooks/
│       └── useWebSocket.ts    # WebSocket интеграция
├── .env.example         # Шаблон переменных окружения
├── docker-compose.yml   # Docker оркестрация
├── SETUP.md            # Эта инструкция
└── README.md           # Общее описание проекта
```

---

## WebSocket Protocol

### Client → Server (типы сообщений)

```json
// Загрузить уровень
{"type": "load_level", "payload": {"image_id": "smiley_01"}}

// Раскрасить пиксель
{"type": "paint_pixel", "payload": {"pixel_id": 25, "color_number": 2}}

// Стереть пиксель
{"type": "erase_pixel", "payload": {"pixel_id": 25}}

// Сбросить уровень
{"type": "reset_game", "payload": {}}
```

### Server → Client (типы ответов)

```json
// Состояние игры
{
  "type": "pixel_art_state",
  "payload": {
    "image_id": "smiley_01",
    "width": 8,
    "height": 8,
    "pixels": [...],
    "palette": {"1": "#ffeb3b", "2": "#000000"},
    "progress": {
      "correct_pixels": 10,
      "total_pixels": 64,
      "is_completed": false
    }
  }
}

// Обновление пикселя
{
  "type": "pixel_update",
  "payload": {
    "success": true,
    "correct": true,
    "pixel_id": 25,
    "color": 2,
    "progress": {...}
  }
}

// Завершение уровня
{
  "type": "image_completed",
  "payload": {
    "message": "Congratulations! Level completed!",
    "total_pixels": 64
  }
}
```

---

## Troubleshooting

### ❌ WebSocket не подключается

**Проблема**: Frontend не может подключиться к Backend через WebSocket

**Решение**:
```bash
# Проверьте, что backend запущен
curl http://localhost:8000

# Проверьте переменную окружения
# В .env должно быть:
NEXT_PUBLIC_BACKEND_WS_URL=wss://your-backend-tunnel.trycloudflare.com/ws

# Перезапустите frontend
docker-compose restart frontend
```

### ❌ Bot не отвечает

**Проблема**: Бот не реагирует на команды

**Решение**:
```bash
# Проверьте логи бота
docker-compose logs bot

# Проверьте токен в .env
# TELEGRAM_BOT_TOKEN должен быть валидным от @BotFather

# Перезапустите бота
docker-compose restart bot
```

### ❌ Mini App не открывается в Telegram

**Проблема**: При нажатии кнопки ничего не происходит

**Решение**:
1. Убедитесь, что `WEB_APP_URL` в `.env` - это **HTTPS** URL (из Cloudflare Tunnel)
2. URL должен быть **доступен** из интернета
3. Перезапустите бота после изменения `.env`:
   ```bash
   docker-compose restart bot
   ```

### ❌ Изображения не генерируются

**Проблема**: Ошибка при загрузке фото в бота

**Решение**:
```bash
# Проверьте логи backend
docker-compose logs backend

# Убедитесь, что библиотеки установлены
docker-compose exec backend pip list | grep -E "Pillow|numpy|scikit-learn"

# Пересоберите backend
docker-compose build backend
docker-compose up -d backend
```

### ❌ Redis connection failed

**Проблема**: Backend не может подключиться к Redis

**Решение**:
```bash
# Проверьте статус Redis
docker-compose ps redis

# Должен быть "healthy"
# Если нет, перезапустите
docker-compose restart redis

# Проверьте подключение вручную
docker-compose exec redis redis-cli ping
# Должен вернуть: PONG
```

### ❌ Ошибки TypeScript во frontend

**Проблема**: Ошибки компиляции TypeScript

**Решение**:
```bash
# Установите зависимости
cd frontend
npm install

# Пересоберите контейнер
docker-compose build frontend
docker-compose up -d frontend
```

---

## Production Deployment

### 1. Frontend (Vercel - бесплатно)

```bash
cd frontend
npm install -g vercel
vercel login
vercel
```

При деплое укажите переменные окружения:
- `NEXT_PUBLIC_BACKEND_WS_URL` - WebSocket URL продакшн backend
- `NEXT_PUBLIC_BACKEND_API_URL` - HTTP API URL продакшн backend

### 2. Backend (Railway / Render / VPS)

**Railway:**
1. Подключите GitHub репозиторий
2. Укажите `backend` как root directory
3. Добавьте переменные окружения:
   - `REDIS_URL` - managed Redis URL
   - `ADMIN_TELEGRAM_IDS`

**Render:**
1. Создайте Web Service
2. Build Command: `pip install -r requirements.txt`
3. Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`

### 3. Redis (Production)

Используйте managed Redis:
- **Railway**: встроенный Redis plugin
- **Redis Cloud**: https://redis.com (бесплатный tier 30MB)
- **AWS ElastiCache**
- **DigitalOcean Managed Redis**

### 4. Bot (VPS или контейнер)

```bash
# На сервере
git clone your-repo
cd PixelArtGame/bot
pip install -r requirements.txt

# Используйте systemd или PM2 для автозапуска
python main.py
```

### 5. Обновите .env для продакшна

```env
TELEGRAM_BOT_TOKEN=your_bot_token
ADMIN_TELEGRAM_IDS=your_real_id

WEB_APP_URL=https://your-app.vercel.app
MINI_APP_URL=https://your-app.vercel.app

NEXT_PUBLIC_BACKEND_WS_URL=wss://your-backend.railway.app/ws
NEXT_PUBLIC_BACKEND_API_URL=https://your-backend.railway.app/api

REDIS_URL=redis://your-managed-redis-url:6379
```

---

## Полезные команды Docker

```bash
# Просмотр всех контейнеров
docker-compose ps

# Остановка конкретного сервиса
docker-compose stop backend

# Запуск конкретного сервиса
docker-compose start backend

# Пересборка после изменения кода
docker-compose build

# Пересборка и запуск
docker-compose up -d --build

# Удалить все данные (volumes)
docker-compose down -v

# Войти в контейнер
docker-compose exec backend bash
docker-compose exec frontend sh

# Просмотр использования ресурсов
docker stats
```

---

## Расширение проекта

### Добавление новых уровней вручную

Создайте JSON файл в `backend/images/`:

```json
{
  "image_id": "heart_01",
  "name": "Heart",
  "width": 16,
  "height": 16,
  "total_pixels": 256,
  "difficulty": "medium",
  "palette": {
    "1": "#ff0000",
    "2": "#ffffff"
  },
  "pixels": [
    {"pixel_id": 1, "color_number": 2, "current_color": null},
    ...
  ]
}
```

Уровень автоматически появится в списке.

### Добавление новых функций

1. **Backend**: добавьте обработчик в `main.py` (WebSocket endpoint)
2. **Frontend**: добавьте компонент в `components/`
3. **Bot**: добавьте handler в `bot/handlers/`

---

Готово! 🎨 Приятной разработки!
