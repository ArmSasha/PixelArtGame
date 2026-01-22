# Что изменилось - упрощенная конфигурация

## Было → Стало

### .env файл (20+ переменных → 7 переменных)

#### ❌ Старая версия (избыточная)
```env
# Backend
BACKEND_HOST=localhost
BACKEND_PORT=8000
BACKEND_URL=http://backend:8000

# Redis
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=
REDIS_URL=redis://redis:6379

# Bot
TELEGRAM_BOT_TOKEN=...
ADMIN_TELEGRAM_IDS=...
WEB_APP_URL=https://...
MINI_APP_URL=https://...  # дубликат WEB_APP_URL

# Frontend
NEXT_PUBLIC_BACKEND_WS_URL=wss://.../ws
NEXT_PUBLIC_BACKEND_API_URL=https://.../api
```

#### ✅ Новая версия (минималистичная)
```env
# Bot
TELEGRAM_BOT_TOKEN=...
ADMIN_TELEGRAM_IDS=...

# Redis (только URL)
REDIS_URL=redis://redis:6379

# Frontend URL для бота
WEB_APP_URL=https://...

# Backend URLs для frontend
NEXT_PUBLIC_WS_URL=wss://.../ws
NEXT_PUBLIC_API_URL=https://...
```

---

## Что убрано

### 1. Redis отдельные параметры
**Было**: `REDIS_HOST`, `REDIS_PORT`, `REDIS_DB`, `REDIS_PASSWORD`  
**Стало**: Только `REDIS_URL`

**Причина**: Docker Compose использует сервисы по именам (`redis:6379`), отдельные параметры избыточны.

### 2. Backend URL в боте
**Было**: `BACKEND_URL=http://backend:8000` в `.env`  
**Стало**: Захардкожено в `bot/handlers/admin.py`

**Причина**: В Docker Compose backend всегда доступен по `http://backend:8000`, параметр не нужен.

### 3. Дубликат MINI_APP_URL
**Было**: `WEB_APP_URL` и `MINI_APP_URL` с одинаковыми значениями  
**Стало**: Только `WEB_APP_URL`

**Причина**: Оба служили для одной цели - URL frontend'а для кнопки бота.

### 4. /api в конце API URL
**Было**: `NEXT_PUBLIC_BACKEND_API_URL=https://.../api`  
**Стало**: `NEXT_PUBLIC_API_URL=https://...` (без `/api`)

**Причина**: Префикс `/api` добавляется в коде frontend'а (`${apiUrl}/api/levels`), дублирование не нужно.

### 5. BACKEND_ префикс в frontend переменных
**Было**: `NEXT_PUBLIC_BACKEND_WS_URL`, `NEXT_PUBLIC_BACKEND_API_URL`  
**Стало**: `NEXT_PUBLIC_WS_URL`, `NEXT_PUBLIC_API_URL`

**Причина**: Короче и соответствует template (telegram-alcogame).

---

## Изменения в коде

### backend/redis_client.py
```python
# Было
redis_host = os.getenv("REDIS_HOST", "localhost")
redis_port = int(os.getenv("REDIS_PORT", "6379"))
redis_db = int(os.getenv("REDIS_DB", "0"))
redis_client = redis.Redis(host=redis_host, port=redis_port, db=redis_db, decode_responses=True)

# Стало
redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
redis_client = redis.from_url(redis_url, decode_responses=True)
```

### bot/config.py
```python
# Было
BACKEND_URL = os.getenv("BACKEND_URL", "http://backend:8000")
WEB_APP_URL = os.getenv("WEB_APP_URL", "https://...")
MINI_APP_URL = os.getenv("MINI_APP_URL", "https://...")

# Стало
WEB_APP_URL = os.getenv("WEB_APP_URL", "https://...")
```

### bot/handlers/admin.py
```python
# Было
from bot.config import BACKEND_URL
async with aiohttp.ClientSession() as session:
    async with session.post(f"{BACKEND_URL}/api/admin/generate-level", ...) as resp:

# Стало
backend_url = "http://backend:8000"  # Docker network
async with aiohttp.ClientSession() as session:
    async with session.post(f"{backend_url}/api/admin/generate-level", ...) as resp:
```

### frontend/hooks/useWebSocket.ts
```typescript
// Было
const wsUrl = process.env.NEXT_PUBLIC_BACKEND_WS_URL || 'ws://localhost:8000/ws';

// Стало
const wsUrl = process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:8000/ws';
```

### frontend/components/LevelSelector.tsx
```typescript
// Было
const apiUrl = process.env.NEXT_PUBLIC_BACKEND_API_URL || 'http://localhost:8000';
const response = await fetch(`${apiUrl}/levels`);

// Стало
const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
const response = await fetch(`${apiUrl}/api/levels`);
```

---

## Преимущества новой версии

✅ **Меньше переменных**: 7 вместо 20+  
✅ **Проще настройка**: Только токен + туннели  
✅ **Меньше ошибок**: Нет дублирования значений  
✅ **Соответствие template**: Как в telegram-alcogame  
✅ **Быстрый старт**: Скопировать .env.example, вставить 3 значения, запустить  

---

## Миграция существующих проектов

Если у вас уже был старый `.env`:

```powershell
# 1. Создайте новый .env из шаблона
Copy-Item .env.example .env

# 2. Перенесите только эти значения из старого .env:
# - TELEGRAM_BOT_TOKEN
# - ADMIN_TELEGRAM_IDS
# - WEB_APP_URL (был WEB_APP_URL или MINI_APP_URL)
# - NEXT_PUBLIC_WS_URL (был NEXT_PUBLIC_BACKEND_WS_URL, уберите /api если было)
# - NEXT_PUBLIC_API_URL (был NEXT_PUBLIC_BACKEND_API_URL, уберите /api с конца!)

# 3. Перезапустите все сервисы
docker-compose down
docker-compose up -d
```

---

## Вопросы

**Q: А если мне нужен другой Redis?**  
A: Измените `REDIS_URL=redis://другой-хост:6379`

**Q: А если backend на другом хосте в production?**  
A: Раскомментируйте и измените hardcoded URL в `bot/handlers/admin.py`:
```python
backend_url = os.getenv("BACKEND_URL", "http://backend:8000")
```
И добавьте `BACKEND_URL` в `.env`

**Q: Почему в docker-compose.yml остались некоторые переменные?**  
A: Для override значений в production. По умолчанию fallback на захардкоженные Docker network URLs.
