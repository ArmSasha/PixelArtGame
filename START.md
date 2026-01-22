# 🚀 Быстрый старт за 5 минут

## 1️⃣ Подготовка (1 минута)

```powershell
# Создайте .env
Copy-Item .env.example .env

# Откройте .env и заполните:
# TELEGRAM_BOT_TOKEN=токен_от_@BotFather
# ADMIN_TELEGRAM_IDS=ваш_user_id_от_@userinfobot
```

## 2️⃣ Запуск Docker (2 минуты)

```powershell
docker-compose up -d
```

✅ Backend: http://localhost:8000  
✅ Frontend: http://localhost:3000  
✅ Redis: localhost:6379  

## 3️⃣ Cloudflare Tunnel (2 минуты)

```powershell
# Установка (один раз)
npm install -g cloudflared

# Терминал 1
cloudflared tunnel --url http://localhost:3000
# Скопируйте URL → .env → WEB_APP_URL

# Терминал 2  
cloudflared tunnel --url http://localhost:8000
# Скопируйте URL → .env → NEXT_PUBLIC_WS_URL (добавьте /ws)
#                        → NEXT_PUBLIC_API_URL (без /api!)

# Перезапуск
docker-compose restart
```

## ✅ Готово!

Откройте бота в Telegram → `/start` → "🎨 Открыть игру"

---

**Подробнее**: [QUICKSTART.md](QUICKSTART.md) | [SETUP.md](SETUP.md) | [CLOUDFLARE.md](CLOUDFLARE.md)
