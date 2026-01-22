# 📚 Навигация по документации

Проект содержит несколько документов для разных сценариев использования.

## 🚀 Для быстрого старта

1. **[START.md](START.md)** - **Начните отсюда!** Запуск за 5 минут
2. **[QUICKSTART.md](QUICKSTART.md)** - Подробный пошаговый гайд для начинающих

## ⚙️ Для разработки

3. **[SETUP.md](SETUP.md)** - Полная инструкция:
   - Локальная разработка
   - Ручной запуск сервисов
   - Troubleshooting
   - Production деплой

4. **[CLOUDFLARE.md](CLOUDFLARE.md)** - Настройка HTTPS туннелей:
   - Установка Cloudflare Tunnel
   - Конфигурация для Telegram
   - Альтернативы (ngrok, localtunnel)

5. **[MIGRATION.md](MIGRATION.md)** - Упрощенная конфигурация:
   - Что изменилось в .env (20+ → 7 переменных)
   - Миграция со старой версии
   - Изменения в коде

6. **[DOCKER_COMMANDS.md](DOCKER_COMMANDS.md)** - Справочник команд Docker:
   - Управление сервисами
   - Просмотр логов
   - Отладка
   - Очистка

## 📖 Общая информация

7. **[README.md](README.md)** - Обзор проекта:
   - Архитектура
   - Технологии
   - API endpoints
   - WebSocket протокол
   - Структура проекта

---

## Какой файл читать?

### Я только начинаю

➡️ **[START.md](START.md)** → **[QUICKSTART.md](QUICKSTART.md)**

### Хочу понять архитектуру

➡️ **[README.md](README.md)**

### Нужна HTTPS для Telegram

➡️ **[CLOUDFLARE.md](CLOUDFLARE.md)**

### Разрабатываю и встретил ошибку

➡️ **[SETUP.md](SETUP.md)** (раздел Troubleshooting)

### Работаю с Docker

➡️ **[DOCKER_COMMANDS.md](DOCKER_COMMANDS.md)**

### Готов к production деплою

➡️ **[SETUP.md](SETUP.md)** (раздел Production Deployment)

### Сравнение со старой версией

➡️ **[MIGRATION.md](MIGRATION.md)**

---

## Структура файлов проекта

```text
PixelArtGame/
├── 📚 Документация
│   ├── START.md                 # ⭐ Быстрый старт
│   ├── QUICKSTART.md            # 📖 Подробный гайд
│   ├── SETUP.md                 # ⚙️ Полная инструкция
│   ├── CLOUDFLARE.md            # ☁️ HTTPS туннели
│   ├── MIGRATION.md             # 🔄 Упрощенная конфигурация
│   ├── DOCKER_COMMANDS.md       # 🐳 Команды Docker
│   ├── README.md                # 📋 Обзор проекта
│   └── DOCS.md                  # 📚 Этот файл
│
├── ⚙️ Конфигурация
│   ├── .env.example             # Шаблон переменных
│   ├── docker-compose.yml       # Docker оркестрация
│   └── .gitignore
│
├── 🚀 Backend (FastAPI)
│   ├── main.py                  # WebSocket endpoints
│   ├── redis_client.py
│   ├── models/                  # Pydantic схемы
│   ├── services/
│   │   ├── pixel_art/          # Игровая логика
│   │   └── image_processor/    # Генератор уровней
│   └── images/                  # JSON уровни
│       └── smiley_01.json
│
├── 🤖 Bot (aiogram)
│   ├── main.py
│   ├── config.py
│   └── handlers/
│       ├── start.py            # /start команда
│       └── admin.py            # Загрузка фото
│
└── 🎨 Frontend (Next.js)
    ├── app/
    │   ├── page.tsx            # Главная страница
    │   └── layout.tsx
    ├── components/
    │   ├── PixelGrid.tsx       # Сетка пикселей
    │   ├── ColorPalette.tsx    # Палитра
    │   └── LevelSelector.tsx   # Выбор уровня
    └── hooks/
        └── useWebSocket.ts     # WebSocket логика
```

---

## Быстрые ссылки

- 🐛 **Ошибки**: [SETUP.md - Troubleshooting](SETUP.md#troubleshooting)
- ☁️ **HTTPS туннель**: [CLOUDFLARE.md](CLOUDFLARE.md)
- 🐳 **Docker команды**: [DOCKER_COMMANDS.md](DOCKER_COMMANDS.md)
- 🚀 **Production**: [SETUP.md - Production](SETUP.md#production-deployment)
- 📡 **WebSocket API**: [README.md - Protocol](README.md#websocket-message-protocol)

---

Приятной разработки! 🎨
