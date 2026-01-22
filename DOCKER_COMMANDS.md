# Полезные команды Docker Compose

## Запуск и остановка

```powershell
# Запустить все сервисы
docker-compose up -d

# Запустить с пересборкой
docker-compose up -d --build

# Остановить все сервисы
docker-compose down

# Остановить и удалить volumes (данные)
docker-compose down -v
```

## Логи

```powershell
# Логи всех сервисов (real-time)
docker-compose logs -f

# Логи конкретного сервиса
docker-compose logs -f backend
docker-compose logs -f bot
docker-compose logs -f frontend
docker-compose logs -f redis

# Последние 100 строк
docker-compose logs --tail=100 backend
```

## Статус и управление

```powershell
# Статус всех сервисов
docker-compose ps

# Перезапустить все сервисы
docker-compose restart

# Перезапустить конкретный сервис
docker-compose restart backend
docker-compose restart bot

# Остановить конкретный сервис
docker-compose stop frontend

# Запустить остановленный сервис
docker-compose start frontend
```

## Пересборка

```powershell
# Пересобрать конкретный сервис
docker-compose build backend

# Пересобрать все сервисы
docker-compose build

# Пересобрать без кэша
docker-compose build --no-cache backend

# Пересобрать и запустить
docker-compose up -d --build backend
```

## Доступ к контейнерам

```powershell
# Войти в контейнер (bash)
docker-compose exec backend bash
docker-compose exec bot bash

# Войти в контейнер (sh)
docker-compose exec frontend sh

# Выполнить команду без входа
docker-compose exec backend ls -la
docker-compose exec backend pip list
docker-compose exec frontend npm list
```

## Работа с Redis

```powershell
# Войти в Redis CLI
docker-compose exec redis redis-cli

# Проверить подключение
docker-compose exec redis redis-cli ping

# Получить все ключи
docker-compose exec redis redis-cli KEYS "*"

# Очистить все данные
docker-compose exec redis redis-cli FLUSHALL
```

## Отладка

```powershell
# Просмотр использования ресурсов
docker stats

# Информация о контейнере
docker inspect pixelart_backend

# Проверка сети
docker network ls
docker network inspect pixelart_pixelart_network

# Проверка volumes
docker volume ls
docker volume inspect pixelart_redis_data
```

## Очистка

```powershell
# Удалить остановленные контейнеры
docker container prune

# Удалить неиспользуемые образы
docker image prune

# Удалить неиспользуемые volumes
docker volume prune

# Удалить всё неиспользуемое
docker system prune -a
```

## Troubleshooting

### Backend не стартует

```powershell
# Проверить логи
docker-compose logs backend

# Пересобрать с нуля
docker-compose build --no-cache backend
docker-compose up -d backend
```

### Redis connection failed

```powershell
# Проверить статус
docker-compose ps redis

# Проверить health check
docker inspect pixelart_redis | findstr Health

# Перезапустить
docker-compose restart redis
```

### Frontend ошибки при сборке

```powershell
# Удалить node_modules и пересобрать
docker-compose exec frontend rm -rf node_modules
docker-compose restart frontend

# Полная пересборка
docker-compose build --no-cache frontend
docker-compose up -d frontend
```

## Production

```powershell
# Запуск в production режиме (без --reload)
docker-compose -f docker-compose.prod.yml up -d

# Просмотр логов production
docker-compose -f docker-compose.prod.yml logs -f
```
