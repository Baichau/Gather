# Product rules

## Publishing
- Any authenticated adult account can publish immediately.
- No manual pre-approval queue.
- Enforce validation, rate limits and abuse reporting; emergency takedown remains available.

## Reputation
- Only an attendee with an organizer-confirmed `attended=true` participation can review.
- One review per attendee per event.
- Organizers cannot review themselves.
- No-show status is not equivalent to a review.
- New organizers are labelled “New”; do not display a fabricated rating.

## Capacity and attendance
- Joining must be atomic under concurrent requests; current endpoint uses row locking and should be load-tested.
- Leaving frees a place.
- Attendance is confirmed after the event by the organizer in the initial release.
- Add attendee check-in code/QR as a later fraud-resistance improvement.

## Ads
- Ads disabled by default.
- Sponsored placements must be labelled “Sponsored”.
- Payment must never buy or alter organic reputation.
- Avoid targeting based on precise location or sensitive personal data.
