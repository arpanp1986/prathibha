# Events & promotions — CMS guide

Open https://app.pagescms.org/github/arpanp1986/prathibha/main/file/events and create one event entry. Set status **Draft** while preparing, then **Published** to make it visible. Use an ISO date (YYYY-MM-DD) for event date, promotion dates and registration deadline. Times are interpreted as India calendar dates; the event date and deadline include the entire day. The optional time is display text, not an hourly cutoff.

- Dedicated homepage feature: on by default for published upcoming events unless explicitly switched off.
- Fourth slider slide: opt in; the earliest eligible event with a poster wins. Three programme slides always remain.
- Announcement bar: opt in; earliest eligible undismissed event, one at a time across pages.
- Pop-up: opt in; homepage only, after 2.5 seconds if no other dialog or interactive element is active. Native dialog supports Escape, focus trapping and visible close controls. Once per event per session (sessionStorage); no more than one auto-popup per page load. If storage is unavailable, dismissal is remembered only for the current page.
- Registration: use the existing secure external registration URL. The website hides its registration button after the deadline or if status is Registration closed. The external provider must independently stop accepting submissions.
- Archive: automatic after the event date in IST. Past event status forces archival; Cancelled and Draft are excluded from generated pages. Invalid promotion windows suppress promotions. Registration closes at end of the event date by default.
- Promotion start defaults to immediately; promotion end defaults to event date and cannot extend beyond it.
- Stable event identifier: optional, recommended (e.g. annual-art-festival-2027). If missing, a deterministic identifier is derived from date and title. Keep identifiers unique and stable.

One event entry controls all surfaces. No separate homepage campaign fields. No real upcoming event has been invented; the existing 25 December 2025 event remains archived. With JavaScript unavailable, the event directory and details remain readable, but date-based promotion and registration controls are deliberately not activated. The static repository is public: Draft only means omitted from the generated website, not confidential. No credentials, private attendee information or response data belong in CMS.

Review preview after every CMS save. Final form integration and DNS cutover remain deferred.

The initial HTML now classifies real CMS events using the build's IST date and renders eligible homepage features immediately, without waiting for JavaScript. Empty-state text is hidden whenever that list contains events. JavaScript still refreshes dates during visits. Without JavaScript, the initial deployment-time status remains visible until the next build; registration links remain inactive. Tests check actual CMS records in both initial HTML and the browser as well as isolated date fixtures.

Regression note: if a real CMS event enables a pop-up, ordinary slider and navigation tests simulate a visitor who has already dismissed it in the session, while separate fresh-session event fixtures still test its appearance, Escape, close button and session dismissal. This prevents promotional content from blocking unrelated test interactions or publication. No production pop-up setting is changed.
