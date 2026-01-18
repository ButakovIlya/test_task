# Payouts Service

REST-сервис управления заявками на выплату.

## Stack

-   Django + DRF\
-   Celery + Redis\
-   PostgreSQL\
-   DDD слои: **Domain / Application (Use Cases) / Infrastructure /
    Presentation**\
-   Опционально: `Idempotency-Key` для безопасного создания заявок

------------------------------------------------------------------------

## Быстрый старт (локально без Docker)

1)  Установка зависимостей:

``` bash
poetry install
cp .env.example .env
```

2)  Поднять Postgres и Redis:

``` bash
docker compose up -d db redis
```

3)  Миграции:

``` bash
make migrate
```

4)  Запуск API:

``` bash
make run
```

5)  Запуск Celery worker:

``` bash
make worker
```

6)  Тесты:

``` bash
make test
```

### Документация

-   Swagger UI: `GET /api/docs/`
-   OpenAPI schema: `GET /api/schema/`

------------------------------------------------------------------------

## API

-   `GET /api/payouts/`
-   `GET /api/payouts/{id}/`
-   `POST /api/payouts/`
-   `PATCH /api/payouts/{id}/` (в основном статус)
-   `DELETE /api/payouts/{id}/`

### Idempotency (опционально)

Передайте заголовок `Idempotency-Key`. - Если ключ уже использован с тем
же payload --- вернётся существующая заявка\
- Если с другим payload --- `409 Conflict`

------------------------------------------------------------------------

## Быстрый старт (Docker Compose)

``` bash
docker compose up --build
```

API будет доступно:

    http://localhost:8000/api/

------------------------------------------------------------------------

# Как я представляю деплой в прод

### Необходимые сервисы

В продакшене проект требует минимум четыре компонента:

1.  **PostgreSQL** --- основное хранилище данных\
2.  **Redis** --- брокер и backend для Celery\
3.  **Django API** --- HTTP-сервис для клиентов\
4.  **Celery Worker** --- фоновая обработка заявок

Опционально (рекомендуется): - **Nginx** перед Django\
- **Monitoring (Prometheus / Grafana / Sentry)**\
- **Logging (ELK или Loki)**

------------------------------------------------------------------------

### Как запускать сервисы в реальной системе

#### Django API

Не через `runserver`, а через **gunicorn**:

``` bash
gunicorn config.wsgi:application   --bind 0.0.0.0:8000   --workers 3   --threads 4   --timeout 120
```

Перед ним обычно стоит **Nginx**, который: - терминирует HTTPS\
- проксирует трафик в gunicorn\
- обслуживает статику

#### Celery Worker

``` bash
celery -A config worker -l INFO
```

В проде: - запускается как отдельный сервис (systemd / docker / k8s
job)\
- масштабируется горизонтально при росте нагрузки

------------------------------------------------------------------------

### Надёжность и финтех-подход

В бизнес-логике реализованы базовые гарантии надёжности:

-   **Фоновая задача ставится только после коммита БД**\
    (`transaction.on_commit`) --- исключает «висящие» задачи без данных.

-   В Celery-задаче используется:

    -   `select_for_update` --- защита от гонок\
    -   проверка текущего статуса перед изменением

-   **Контролируемые переходы статусов**\
    (например, нельзя перепрыгнуть из `NEW` сразу в `APPROVED`).

-   **Idempotency-Key (опционально)**\
    защищает от двойных выплат при сетевых сбоях или ретраях клиента.

------------------------------------------------------------------------

### Минимальные шаги подготовки окружения

1)  Подготовить сервер (Ubuntu 22.04+):

``` bash
sudo apt update && sudo apt install -y docker docker-compose
```

2)  Развернуть сервисы:

``` bash
docker compose up -d
```

3)  Проверить работоспособность:

```{=html}
<!-- -->
```
    GET /api/payouts/
    GET /api/docs/

4)  Настроить:

-   переменные окружения (`.env`)\
-   HTTPS (Nginx + Certbot)\
-   резервное копирование PostgreSQL\
-   мониторинг ошибок (Sentry)
