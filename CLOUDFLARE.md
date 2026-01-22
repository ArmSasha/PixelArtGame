# Cloudflare Tunnel - Быстрая настройка

## Зачем нужен Cloudflare Tunnel?

Telegram Mini Apps требуют **HTTPS** для работы. Cloudflare Tunnel создает безопасный HTTPS туннель к вашему локальному серверу **бесплатно** и **без регистрации**.

---

## Установка

### Windows (PowerShell)
```powershell
npm install -g cloudflared
```

### macOS
```bash
brew install cloudflare/cloudflare/cloudflared
```

### Linux
```bash
# Debian/Ubuntu
wget https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
sudo dpkg -i cloudflared-linux-amd64.deb

# Или скачайте с GitHub: https://github.com/cloudflare/cloudflared/releases
```

---

## Использование

### Запуск туннелей

**Терминал 1 - Frontend туннель:**
```bash
cloudflared tunnel --url http://localhost:3000
```

Вы получите URL вида:
```
https://abc-def-ghi.trycloudflare.com
```

**Терминал 2 - Backend туннель:**
```bash
cloudflared tunnel --url http://localhost:8000
```

Вы получите URL вида:
```
https://xyz-uvw-rst.trycloudflare.com
```

⚠️ **Важно**: Оставьте эти терминалы открытыми! При закрытии туннель прекращает работу.

---

## Настройка .env

Откройте `.env` и замените на ваши реальные URL:

```env
# Frontend URL (используется ботом для кнопки Mini App)
WEB_APP_URL=https://abc-def-ghi.trycloudflare.com

# Backend URLs (используются frontend'ом для подключения)
NEXT_PUBLIC_WS_URL=wss://xyz-uvw-rst.trycloudflare.com/ws
NEXT_PUBLIC_API_URL=https://xyz-uvw-rst.trycloudflare.com
```

**Обратите внимание**:
- `WEB_APP_URL`: URL frontend'а
- `NEXT_PUBLIC_WS_URL`: URL backend'а + `/ws` в конце (протокол `wss://`)
- `NEXT_PUBLIC_API_URL`: URL backend'а, **БЕЗ** `/api`!

---

## Перезапуск сервисов

После обновления `.env` перезапустите Docker:

```bash
docker-compose restart
```

Или только бота (если изменили только `WEB_APP_URL`):

```bash
docker-compose restart bot
```

---

## Проверка работы

1. **Проверьте frontend через туннель:**
   ```bash
   # Откройте в браузере ваш frontend URL
   https://abc-def-ghi.trycloudflare.com
   ```
   Должна открыться страница приложения.

2. **Проверьте backend через туннель:**
   ```bash
   # Откройте в браузере ваш backend URL
   https://xyz-uvw-rst.trycloudflare.com
   ```
   Должен вернуть JSON:
   ```json
   {"message": "Pixel Art Game API", "version": "1.0.0"}
   ```

3. **Проверьте в Telegram:**
   - Откройте вашего бота
   - Отправьте `/start`
   - Нажмите "🎨 Открыть игру"
   - Mini App должен открыться через туннель

---

## Troubleshooting

### ❌ Туннель закрылся

**Проблема**: Терминал с `cloudflared` был закрыт

**Решение**: Запустите команду снова:
```bash
cloudflared tunnel --url http://localhost:3000
```

Вы получите **новый URL**. Обновите `.env` и перезапустите `docker-compose restart`.

### ❌ URL изменился после перезапуска

**Проблема**: Cloudflare Tunnel генерирует случайный URL при каждом запуске

**Решение**: Это нормально для бесплатной версии. Просто:
1. Скопируйте новый URL
2. Обновите `.env`
3. Перезапустите: `docker-compose restart`

**Совет**: Для постоянного URL используйте [Named Tunnels](https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/install-and-setup/tunnel-guide/local/) (требуется аккаунт Cloudflare).

### ❌ Mini App не открывается

**Проблема**: Telegram показывает ошибку или пустую страницу

**Решение**:
1. Убедитесь, что туннели запущены (проверьте терминалы)
2. Проверьте, что URL в `.env` правильные (начинаются с `https://` и `wss://`)
3. Убедитесь, что Docker контейнеры запущены: `docker-compose ps`
4. Перезапустите бота: `docker-compose restart bot`

### ❌ WebSocket не подключается

**Проблема**: Frontend не может подключиться к backend через WebSocket

**Решение**:
1. Проверьте `NEXT_PUBLIC_WS_URL` в `.env` - должен начинаться с `wss://`
2. Убедитесь, что backend туннель запущен
3. Проверьте логи: `docker-compose logs backend`
4. Перезапустите frontend: `docker-compose restart frontend`

---

## Альтернативы Cloudflare Tunnel

### ngrok (популярная альтернатива)

```bash
# Установка
npm install -g ngrok

# Использование
ngrok http 3000  # Frontend
ngrok http 8000  # Backend (в новом терминале)
```

Получите URL вида: `https://abc123.ngrok-free.app`

**Минусы ngrok**:
- Бесплатная версия показывает страницу предупреждения перед редиректом
- Требует создание аккаунта для постоянного использования

### localtunnel

```bash
# Установка
npm install -g localtunnel

# Использование
lt --port 3000  # Frontend
lt --port 8000  # Backend
```

**Минусы**:
- Менее стабильный, чем Cloudflare
- Иногда требует ручной настройки DNS

---

## Production (без туннеля)

Для продакшн деплоя используйте реальный хостинг с HTTPS:

- **Frontend**: Vercel, Netlify, GitHub Pages
- **Backend**: Railway, Render, Fly.io, AWS, DigitalOcean

После деплоя обновите `.env` с постоянными URL:

```env
WEB_APP_URL=https://your-app.vercel.app
NEXT_PUBLIC_BACKEND_WS_URL=wss://your-backend.railway.app/ws
NEXT_PUBLIC_BACKEND_API_URL=https://your-backend.railway.app/api
```

---

Готово! 🚀 Теперь вы можете разрабатывать Telegram Mini App локально.
