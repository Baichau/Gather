# Gather — Telegram Mini App

A local-first activity directory launching in Gomel, Belarus. This repository is the first deployable application foundation: Telegram-authenticated Mini App, Python API, PostgreSQL/PostGIS-ready schema, bot entry point, and Docker development environment.

## Current implementation
- React + TypeScript Mini App shell with Telegram WebApp SDK integration and language selection (Russian, Belarusian, English).
- FastAPI backend with Telegram `initData` HMAC verification (mandatory in production), event browsing/creation/join/leave, attendance and review endpoints.
- SQLAlchemy persistence for users, events, participations, reviews and reports.
- Geospatial event filtering using latitude/longitude and PostGIS-compatible migration path (see `docs/LOCATION.md`).
- aiogram bot entry point for `/start`; reminder worker is a separate service boundary.
- Docker Compose for API, bot, PostgreSQL/PostGIS and Redis.
- Environment template, security notes, deployment and Telegram setup instructions.

## Not yet launch-ready
This is a functioning foundation, not a claim of completed production certification. Before public launch, complete the launch checklist in `docs/LAUNCH_CHECKLIST.md`, configure real secrets, deploy HTTPS, run migrations, configure Telegram group permissions, and test with multiple real Telegram accounts. The attendance verification flow currently requires organizer confirmation; automated geofence/check-in and anti-fraud controls are later hardening tasks.

## Quick start (Windows / PowerShell)
1. Install Docker Desktop and Node.js 20+.
2. Copy `.env.example` to `.env`; set `BOT_TOKEN`, `BOT_USERNAME`, and a long `APP_SECRET`.
3. Run `docker compose up --build`.
4. In another terminal:
   - `cd frontend`
   - `npm install`
   - `npm run dev`
5. For local Telegram testing, expose the frontend and API through an HTTPS tunnel and set `VITE_API_URL` / `WEBAPP_URL`. Telegram Mini Apps require HTTPS for normal deployment.
6. Open `http://localhost:5173` in a browser for local UI testing. Telegram authentication is intentionally not bypassed in production; local dev mode can be enabled with `ALLOW_DEV_AUTH=true` and is never suitable for deployment.

See `docs/TELEGRAM_SETUP.md` and `docs/DEPLOYMENT.md`.

## Build status
The included code is a runnable foundation, not yet a finished public-launch product. The UI/API event flow is present; organizer attendance UX, Telegram forum-topic provisioning, reminder scheduling, production migrations, age-gate enforcement, privacy/legal pages, moderation/report handling UI, automated integration tests and deployment hardening remain required before public release.
