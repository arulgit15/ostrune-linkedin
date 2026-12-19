# Ostrune LinkedIn Publisher (`ostrune-linkedin`)

Automated LinkedIn publishing pipeline for **Ostrune Digital** using the **official LinkedIn REST API** (`POST /rest/posts` + `/rest/images`), **Gemini 2.5 Flash** content strategy, and **Playwright Chromium** rendering `1080×1350` (4:5 portrait) **Sketch Livre** infographics and multi-image swipe decks.

## Features
- **100% Official API Compliance:** Uses `w_member_social` + OpenID Connect (`/v2/userinfo`) with zero browser bots, zero cookie scraping, and zero spam auto-DMs.
- **LinkedIn 2026 Algorithm & SEO Alignment:**
  - **Multi-Image 5-Slide Swipe Decks** (`multiImage`) & **Save-Worthy Infographics** designed for mobile dwell time and bookmarks.
  - Zero external links inside post body text — website links post cleanly as an automatic **first comment**.
  - Business-outcome copy free of developer-jargon lock-in and banned AI clichés.
- **Duplicate Prevention:** Tracks published topic IDs in `state/posted_history.json`.

## GitHub Secrets Required
1. `LINKEDIN_ACCESS_TOKEN` — Generated via LinkedIn Developer Portal (`openid`, `profile`, `w_member_social`). Refresh every 60 days.
2. `GOOGLE_API_KEY` — Gemini API key (`gemini-2.5-flash`).
3. `AUTO_PUBLISH` *(optional)* — Set to `true` to publish live (defaults to dry-run if unset or not `'true'`).

## Schedule
Runs **4× weekly** (`Mon, Wed, Fri, Sun` at `09:30 AM IST` / `04:00 UTC`), plus manual `workflow_dispatch` triggers with `dry_run` and `format` options.
