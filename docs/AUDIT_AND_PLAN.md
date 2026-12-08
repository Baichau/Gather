# Gather repository audit and execution plan

## Audit summary

Gather has a working small foundation, but it is not launch-ready.

### Working areas
- FastAPI API with Telegram `initData` verification.
- SQLAlchemy models for users, events, participations, reviews and reports.
- React/Vite/TypeScript Telegram Mini App shell.
- Russian, Belarusian and English language switching.
- Event discovery, creation, joining, leaving, attendance and reviews in the API.
- Development/deployment documentation and Docker/PostgreSQL/PostGIS setup.

### P0 findings addressed in this batch
- Telegram `auth_date` and user payloads can fail with uncaught server errors instead of a 401.
- Event capacity and join operations needed a waiting-list state and organizer-row locking.
- Event editing/cancellation and profile/account-deletion surfaces were absent.
- Naive datetimes could cause timezone comparison errors.
- Event category input was not restricted in the API.

### Remaining P0/P1 risks
- No automated test suite existed.
- No migration tool or migration history existed; the app currently calls `create_all`.
- No rate limiting or spam controls existed.
- No production monitoring, structured logging or backup automation existed.
- Telegram notification/reminder delivery was not implemented.
- Bot forum-topic behavior was a placeholder and must not be described as private.
- Event detail, organizer management, attendance and review UX remain incomplete.
- Profile privacy, data export, and deletion/legal flows are not complete.

## Prioritized plan

### P0 - Critical correctness and security
1. Harden Telegram authentication and local/development-only auth.
2. Validate timezone-aware event inputs and capacity transitions.
3. Add atomic join/waitlist and leaving behavior with database constraints.
4. Add organizer-only edit/cancel permissions.
5. Add migration framework and backward-compatible schema migrations.
6. Add targeted API tests for authentication, joining, capacity and attendance.

### P1 - Essential product functionality
1. Complete event details and organizer dashboard.
2. Add attendance/review UI and participation history.
3. Improve profile editing and account deletion UX.
4. Add waiting-list promotion and notification hooks.
5. Add report/moderation administration.
6. Add rate limiting and duplicate-submission protection.

### P2 - Design and usability
1. Replace the MVP shell with the Gather design system.
2. Add responsive loading, empty and error states.
3. Improve Telegram safe-area and viewport handling.
4. Complete localization review and accessibility pass.

### P3 - Growth foundations
1. Add analytics event collection and retention metrics.
2. Add saved events and better sharing metadata.
3. Add reminder opt-in and Telegram notifications.
4. Add organizer reliability indicators.

### P4 - Future
- Recommendations, followers, referrals, promoted placements, paid ticketing and native apps.

## Completion approach

This work proceeds in small reviewable batches, preserving existing API behavior. The first batch implements P0 API correctness; later batches add migrations/tests, then complete event and profile UX.
