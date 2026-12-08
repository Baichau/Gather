# Deployment under a $10/month target

## Recommended first deployment
Use one small Linux VPS in a nearby European region, running Docker Compose, with PostgreSQL/PostGIS and Redis on the same private Docker network. Keep database ports closed to the public internet. Configure a domain and HTTPS reverse proxy (Caddy is a simple option).

The $10 ceiling is a target, not a guaranteed quote: VPS prices, taxes, IPv4 charges, backups and domain renewal vary. Start with one VPS and daily encrypted off-site database backups; monitor disk, RAM and backup success. Do not buy managed database or paid analytics at launch unless the budget changes.

## Steps
1. Buy a domain and VPS from a provider you choose; select a small Linux server in Europe.
2. Point DNS A record to the server IP.
3. Install Docker Engine and Compose plugin.
4. Copy this repository to the server; create `.env` from `.env.example`.
5. Set strong unique `APP_SECRET`, `BOT_TOKEN`, `BOT_USERNAME`, `WEBAPP_URL`, database password and CORS origins.
6. Set `APP_ENV=production`, `ALLOW_DEV_AUTH=false`; remove the development user setting.
7. Put Caddy/Nginx in front of the API and frontend, with valid TLS certificates. Do not expose PostgreSQL or Redis ports.
8. Run database migrations (Alembic migration setup is a required pre-launch hardening task; current dev schema uses `create_all`).
9. Build and start services with `docker compose up -d --build`.
10. Configure the Telegram Mini App URL in BotFather.
11. Test `/health`, bot `/start`, Telegram login, event create/join/leave and review permissions.
12. Configure monitoring, log rotation, backups and restore tests.

## Production security gate
Do not publicly launch until migrations, rate limiting, organizer attendance authorization UX, reminder worker, abuse-report review process, privacy policy, terms, age gate, data deletion process and backup restore test are complete.
