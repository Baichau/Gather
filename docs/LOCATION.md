# Location and privacy

- Launch city defaults to Gomel, Belarus.
- Ask permission only after the user taps “Use my location”.
- Use Telegram `WebApp.LocationManager` when available; browser geolocation is a fallback.
- Manual city search must always remain available.
- Save a user's chosen discovery city separately from their exact coordinates.
- Exact user coordinates must not be shown to event organizers or other users.
- Event venue/address and optional event coordinates are public event information and must be clearly labelled before publishing.
- Current API radius filtering uses a Haversine calculation over a city-filtered result set. For scale, migrate event coordinates to PostGIS `geography(Point,4326)`, add a GiST index, and query with `ST_DWithin` / `ST_Distance`.
- Do not infer a user's home address from repeated coordinates; avoid storing precise user coordinates unless there is a clear user-facing need.
