# Sponsor demo

## Presentation mode

Use the local development environment for sponsor demonstrations:

```powershell
# Terminal 1
cd backend
$env:APP_ENV="development"
$env:ALLOW_DEV_AUTH="true"
$env:DATABASE_URL="sqlite+pysqlite:///C:/Users/Lenovo/OneDrive/Desktop/gather/gather-demo.db"
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

# Terminal 2
cd frontend
$env:VITE_API_URL="http://127.0.0.1:8000"
npm run dev -- --host 127.0.0.1
```

Open `http://127.0.0.1:5173`.

## Recommended demo sequence

1. Show activity discovery and category/search filtering.
2. Open an activity and show the organizer, capacity and location information.
3. Join an activity, then leave it.
4. Open **Create** and publish a sponsor meeting or community event.
5. Open **Profile** to show hosted activities and participation history.
6. Switch Russian, Belarusian and English.
7. Resize to a 390 px mobile viewport.

## Demo behavior

- Development mode creates five Gomel example activities when the demo database is empty.
- The local developer account acts as a normal participant and can also create activities.
- Demo data is local only and must not be used as production seed data.
- Telegram authentication is represented in the UI; sponsor testing without Telegram should use development auth only.

## Before sharing publicly

- Configure real Telegram credentials.
- Use PostgreSQL/Neon or a production database.
- Set `APP_ENV=production` and disable development authentication.
- Configure HTTPS and production CORS origins.
- Replace `create_all` with reviewed migrations.
- Configure backups, monitoring and Telegram bot credentials.
