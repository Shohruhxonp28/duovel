# DUOVEL 🗺️

> AI-powered tourism, discovery and local business platform for Uzbekistan.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.13, Django 5, DRF, PostgreSQL, Redis, Celery |
| Bot | Python 3.13, Aiogram 3.x, Redis FSM |
| Frontend | Next.js 15, TypeScript, TailwindCSS |
| Storage | MinIO (S3-compatible) |
| Proxy | Nginx |
| Auth | Telegram Login Widget + JWT |

---

## Quick Start

### 1. Clone & configure

```bash
git clone https://github.com/your-org/duovel.git
cd duovel
cp .env.example .env
```

Edit `.env` and fill in your real values — especially:
- `TELEGRAM_BOT_TOKEN` — get from [@BotFather](https://t.me/botfather)
- `TELEGRAM_BOT_USERNAME` — your bot's username
- `SECRET_KEY` — generate a strong random string
- `POSTGRES_PASSWORD`, `REDIS_PASSWORD`, `MINIO_ROOT_PASSWORD` — change defaults
- `DJANGO_SUPERUSER_PASSWORD` — admin password
- `NEXT_PUBLIC_YANDEX_MAPS_KEY` — from [Yandex Maps API](https://yandex.com/maps-api/)

### 2. Launch

```bash
docker compose up --build
```

Services start in order. First boot takes ~2 minutes while dependencies initialize.

### 3. Access

| Service | URL |
|---------|-----|
| Frontend (Mini App) | http://localhost |
| Django Admin | http://localhost/admin |
| API Docs (Swagger) | http://localhost/api/docs |
| API Redoc | http://localhost/api/redoc |
| MinIO Console | http://localhost:9001 |

### 4. Default admin

Username: `admin` (or value of `DJANGO_SUPERUSER_USERNAME`)  
Password: as set in `DJANGO_SUPERUSER_PASSWORD`

---

## Architecture

```
┌─────────────────────────────────────────────┐
│                   Nginx                      │
│     (reverse proxy, static files, SSL)       │
└────┬──────────────┬──────────────────────────┘
     │              │
     ▼              ▼
┌─────────┐    ┌──────────┐
│ Next.js │    │  Django  │
│Frontend │    │   API    │
└─────────┘    └────┬─────┘
                    │
         ┌──────────┼──────────┐
         ▼          ▼          ▼
    ┌─────────┐ ┌───────┐ ┌──────┐
    │Postgres │ │ Redis │ │MinIO │
    └─────────┘ └───┬───┘ └──────┘
                    │
              ┌─────┴─────┐
              ▼           ▼
         ┌────────┐  ┌─────────┐
         │Celery  │  │Aiogram  │
         │Worker  │  │   Bot   │
         └────────┘  └─────────┘
```

## API Endpoints

### Authentication
- `POST /api/v1/auth/telegram/` — Telegram Login Widget
- `POST /api/v1/auth/telegram/mini-app/` — Telegram Mini App
- `POST /api/v1/auth/token/refresh/` — Refresh JWT
- `POST /api/v1/auth/logout/` — Logout

### Places
- `GET /api/v1/places/` — List places
- `GET /api/v1/places/{slug}/` — Place detail
- `GET /api/v1/places/nearby/?lat=&lon=&radius=` — Nearby places
- `GET /api/v1/places/featured/` — Featured places
- `GET /api/v1/places/trending/` — Trending places
- `GET /api/v1/search/?q=` — Full-text search

### Full API docs: http://localhost/api/docs

---

## Telegram Bot Commands

| Command | Description |
|---------|-------------|
| `/start` | Main menu & welcome |
| `/help` | Help & command list |
| `/language` | Change language (uz/ru/en) |
| `/profile` | View your profile |
| `/favorites` | View saved places |
| `/settings` | Bot settings |
| `/contact` | Contact support |

---

## Supported Languages

- 🇺🇿 Uzbek (`uz`)
- 🇷🇺 Russian (`ru`)
- 🇬🇧 English (`en`)

Language is detected from:
1. `X-Language` request header
2. User preference in profile
3. `Accept-Language` browser header

---

## User Roles

| Role | Permissions |
|------|-------------|
| `user` | Browse, search, review, favorite |
| `business` | + Manage own places, respond to reviews |
| `admin` | + Approve/reject places & reviews, manage users |
| `super_admin` | Full access |

---

## Development

```bash
# Backend only
cd backend
pip install -r requirements.txt
python manage.py runserver

# Bot only
cd bot
pip install -r requirements.txt
python main.py

# Frontend only
cd frontend
npm install
npm run dev
```

---

## Production Checklist

- [ ] Set `DEBUG=False` in `.env`
- [ ] Set strong `SECRET_KEY`
- [ ] Configure real domain in `ALLOWED_HOSTS`
- [ ] Set up SSL (Let's Encrypt + nginx)
- [ ] Configure real `TELEGRAM_BOT_TOKEN`
- [ ] Configure `NEXT_PUBLIC_YANDEX_MAPS_KEY`
- [ ] Set up regular PostgreSQL backups
- [ ] Configure `SENTRY_DSN` for error monitoring
- [ ] Set `TELEGRAM_ADMIN_CHAT_IDS` for alerts

---

## License

MIT © DUOVEL
