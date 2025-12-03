# 🧾 Payout Service — Test Task

Небольшой REST-сервис для управления заявками на выплату средств.  
Проект демонстрирует работу Django + DRF + Celery + PostgreSQL/Redis, аккуратную архитектуру и тестирование.

---

## 🚀 Стек технологий

### Обязательные (по ТЗ):
- **Python 3.10+**
- **Django 4.2**
- **Django REST Framework**
- **Celery**
- **PostgreSQL** (в Docker)
- **Redis** (в Docker)

### Dev-режим (локально):
- **SQLite** — для удобства локальной разработки  
- **Celery** в режиме `task_always_eager=True`

---

## 📦 Функциональность

### 🔹 Модель `Payout`

Поля:
- `id` — UUID
- `amount` — сумма выплаты
- `currency` — строка, 3 буквы
- `recipient_account` — реквизиты/номер счёта
- `recipient_name` — имя получателя
- `status` — `pending | processing | success | failed | canceled`
- `description` — комментарий (опционально)
- `created_at`, `updated_at`

---

## 🔹 REST API

| Метод | Endpoint | Описание |
|-------|----------|----------|
| GET | `/api/payouts/` | список заявок |
| GET | `/api/payouts/{id}/` | получить заявку |
| POST | `/api/payouts/` | создать заявку |
| PATCH | `/api/payouts/{id}/` | обновить статус или часть полей |
| DELETE | `/api/payouts/{id}/` | удалить |

---

## 🔹 Celery обработка

При создании новой заявки автоматически запускается задача:

- получает ID заявки
- устанавливает статус → `pending → processing → success`
- имитирует работу внешней платёжной системы (задержка)
- пишет логи

В dev-режиме выполняется синхронно.

---

# 🛠️ Установка и запуск (локально)

Локальная версия использует **SQLite**, Redis не требуется.

### 1) Установка окружения

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2) Миграции

```bash
python manage.py migrate
```

### 3) Запуск сервера

```bash
python manage.py runserver
```

### 4) Тесты

```bash
python manage.py test
```

> Локально Celery работает в режиме `task_always_eager=True`, поэтому отдельный worker не нужен.

---

# 🐳 Запуск через Docker (prod-режим)

Используются реальные сервисы:

- PostgreSQL  
- Redis  
- Celery worker  

### 1) Запуск

```bash
docker-compose up --build
```

### Сервисы

| Сервис | Порт | Описание |
|--------|------|----------|
| `web` | 8000 | Django API |
| `db` | 5432 | PostgreSQL |
| `redis` | 6379 | брокер/результаты |
| `worker` | — | Celery worker |

### API URL:
👉 http://localhost:8000/api/payouts/

После создания заявки → статус автоматически обновится worker-ом.

---

# 🧪 Тесты

Минимальный набор тестов (по ТЗ):

- тест успешного создания заявки;
- тест вызова Celery-задачи (mock).

Запуск:

```bash
python manage.py test payouts
```

---

# 📁 Makefile

Удобные команды:

```make
make run           # локальный runserver
make test          # тесты
make migrate       # миграции
make worker        # Celery worker (если нужен локально)
make docker-up     # docker-compose up --build
make docker-down   # docker-compose down
```

---

# 🚀 Деплой (общее описание)

Минимальный набор сервисов:

- Django + Gunicorn  
- Celery worker  
- Celery beat (опционально)  
- PostgreSQL  
- Redis  
- NGINX (reverse proxy)  
- Docker / Docker Compose / Kubernetes — зависит от инфраструктуры  

### Шаги развёртывания:

1. Подготовить окружение:
   - создать `.env`
   - настроить переменные окружения (секретный ключ, БД, Redis)

2. Сборка образов:
   ```bash
   docker-compose build
   ```

3. Миграции:
   ```bash
   docker-compose exec web python manage.py migrate
   ```

4. Запуск:
   ```bash
   docker-compose up -d
   ```

5. Настройка домена + HTTPS:
   - NGINX + certbot

---