# Pixel Art Game - Quick Start Guide

## Что создано

✅ **Backend (FastAPI + Redis)** - WebSocket endpoints, игровая логика, генератор уровней  
✅ **Telegram Bot (aiogram)** - команды, admin-функционал загрузки фото  
✅ **Frontend (Next.js)** - Telegram Mini App с компонентами раскраски  
✅ **Docker Compose** - автоматический запуск всех сервисов  
✅ **Cloudflare Tunnel** - HTTPS туннели для разработки  

---

## Шаг 1: Подготовка

### 1.1 Клонируйте проект и перейдите в директорию

```powershell
cd c:\My Projects\KESHA\_Telegram_Bots\PixelArtGame
```

### 1.2 Создайте .env файл

```powershell
Copy-Item .env.example .env
```

### 1.3 Получите Telegram Bot Token

1. Откройте [@BotFather](https://t.me/BotFather) в Telegram
2. Отправьте `/newbot` и следуйте инструкциям
3. Скопируйте токен (выглядит как `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### 1.4 Узнайте ваш Telegram User ID

1. Откройте [@userinfobot](https://t.me/userinfobot) в Telegram
2. Отправьте любое сообщение
3. Скопируйте ваш ID (число вида `123456789`)

### 1.5 Отредактируйте .env

Откройте `.env` в редакторе и заполните:

```env
TELEGRAM_BOT_TOKEN=ваш_токен_от_BotFather
ADMIN_TELEGRAM_IDS=ваш_user_id
REDIS_URL=redis://redis:6379

# Эти переменные обновите после Cloudflare Tunnel
WEB_APP_URL=https://your-cloudflare-tunnel.trycloudflare.com
NEXT_PUBLIC_WS_URL=wss://your-backend-tunnel.trycloudflare.com/ws
NEXT_PUBLIC_API_URL=https://your-backend-tunnel.trycloudflare.com
```

---

## Шаг 2: Запуск сервисов

### 2.1 Запустите Docker Compose

```powershell
docker-compose up -d
```

Первый запуск займет 2-3 минуты (загрузка образов и установка зависимостей).

### 2.2 Проверьте статус

```powershell
docker-compose ps
```

Все сервисы должны быть в статусе `Up`:
- `pixelart_redis`
- `pixelart_backend`
- `pixelart_bot`
- `pixelart_frontend`

### 2.3 Проверьте логи

```powershell
# Все сервисы
docker-compose logs

# Конкретный сервис
docker-compose logs backend
docker-compose logs bot
```

---

## Шаг 3: Настройка Cloudflare Tunnel

⚠️ **Обязательно для Telegram Mini App** - Telegram требует HTTPS!

### 3.1 Установите Cloudflare Tunnel

```powershell
npm install -g cloudflared
```

### 3.2 Запустите туннели

**Терминал 1 - Frontend туннель:**
```powershell
cloudflared tunnel --url http://localhost:3000
```

Скопируйте URL вида: `https://abc-def-ghi.trycloudflare.com`

**Терминал 2 - Backend туннель:**
```powershell
cloudflared tunnel --url http://localhost:8000
```

Скопируйте URL вида: `https://xyz-uvw-rst.trycloudflare.com`

⚠️ **Важно**: Оставьте оба терминала открытыми!

### 3.3 Обновите .env с туннелями

Откройте `.env` и добавьте URL из туннелей:

```env
# Frontend URL (для бота)
WEB_APP_URL=https://abc-def-ghi.trycloudflare.com

# Backend URLs (для frontend)
NEXT_PUBLIC_WS_URL=wss://xyz-uvw-rst.trycloudflare.com/ws
NEXT_PUBLIC_API_URL=https://xyz-uvw-rst.trycloudflare.com
```

**Важно**:
- `WEB_APP_URL`: URL frontend'а (терминал 1)
- `NEXT_PUBLIC_WS_URL`: URL backend'а + `/ws` в конце
- `NEXT_PUBLIC_API_URL`: URL backend'а, **БЕЗ** `/api`!

### 3.4 Перезапустите сервисы

```powershell
docker-compose restart
```

---

## Шаг 4: Тестирование

### 4.1 Проверьте Backend

Откройте в браузере ваш backend tunnel URL:
```
https://xyz-uvw-rst.trycloudflare.com
```

Должен вернуть:
```json
{"message": "Pixel Art Game API", "version": "1.0.0"}
```

### 4.2 Проверьте Frontend

Откройте в браузере ваш frontend tunnel URL:
```
https://abc-def-ghi.trycloudflare.com
```

Должна открыться страница приложения.

### 4.3 Проверьте бота в Telegram

1. Откройте вашего бота в Telegram (по имени из @BotFather)
2. Отправьте `/start`
3. Должна появиться кнопка **"🎨 Открыть игру"**
4. Нажмите кнопку
5. Откроется Mini App со списком уровней
6. Выберите "Smiley Face" и попробуйте раскрасить!

---

## Шаг 5: Admin функции

### 5.1 Создайте новый уровень

1. Найдите любое цветное изображение на компьютере
2. Отправьте фото боту в Telegram
3. Выберите размер сетки (например, **32×32**)
4. Дождитесь обработки (~5-10 секунд)
5. Бот пришлет подтверждение с деталями нового уровня

### 5.2 Проверьте новый уровень

1. В боте нажмите "🎨 Открыть игру"
2. Новый уровень появится в списке
3. Выберите его и начните раскрашивать!

---

## Готово! 🎉

Теперь у вас работающее приложение:
- ✅ Backend с игровой логикой
- ✅ Telegram Bot с admin-панелью
- ✅ Mini App для раскрашивания
- ✅ AI-генерация уровней из фото

---

## Частые проблемы

### ❌ Mini App не открывается

**Решение**:
1. Проверьте, что туннели запущены (оба терминала открыты)
2. Убедитесь, что URL в `.env` правильные
3. Перезапустите: `docker-compose restart bot`

### ❌ WebSocket не подключается

**Решение**:
1. Проверьте `NEXT_PUBLIC_WS_URL` - должен начинаться с `wss://` и заканчиваться на `/ws`
2. Проверьте логи: `docker-compose logs backend`
3. Перезапустите: `docker-compose restart frontend`

### ❌ Изображение не генерируется

**Решение**:
1. Проверьте логи: `docker-compose logs backend`
2. Убедитесь, что ваш ID указан в `ADMIN_TELEGRAM_IDS`
3. Пересоберите backend: `docker-compose build backend && docker-compose up -d backend`

---

## Полезные команды

```powershell
# Просмотр логов
docker-compose logs -f backend

# Перезапуск сервиса
docker-compose restart bot

# Остановка всех сервисов
docker-compose down

# Пересборка после изменений
docker-compose up -d --build

# Удалить все данные
docker-compose down -v
```

---

## Дальнейшие шаги

📖 **Подробная документация**: [SETUP.md](SETUP.md)  
☁️ **Настройка Cloudflare**: [CLOUDFLARE.md](CLOUDFLARE.md)  
🚀 **Production деплой**: см. раздел в [SETUP.md](SETUP.md)

Приятной разработки! 🎨
