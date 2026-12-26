# Python with server-rendered pages for the first release

Date: 2026-12-26

The [first release](../../cases/job-search/PRODUCT.md#first-release-d48) needs
ranking calculations, a scheduled search, a Telegram bot and a web dashboard
with filters and detailed analysis. We chose Python with FastAPI, HTML templates
with HTMX, aiogram, APScheduler and PostgreSQL. The candidate will accept work
by checking behavior and tests, and [mock interviews](../../cases/interview-preparation/GLOSSARY.md)
start as text, so server-rendered pages cover the dashboard with fewer parts
to maintain than a separate client application.

## Considered options

**TypeScript with Next.js, grammY, pg-boss and PostgreSQL** also meets the
requirements. Its types can span the database and the interface, and it suits
highly interactive screens. We rejected it because the first release has no such
screen, and the bot and background jobs would preferably run in a process
separate from Next.js. The margin was small.

## Consequences

- Cover templates with tests that render them, since Python type checking
  stops at the template boundary.
- Schedule the search (D46) with an APScheduler interval trigger. A cron step
  over days of the month restarts each month and breaks the three-day interval.
- Revisit the interface choice when a live voice mock interview or another
  highly interactive screen enters scope. First consider a JavaScript client for
  that screen alone, keeping the Python services.

Opening sources, application delivery channels, the language model provider,
hosting and the choice between conventional code and agents remain undecided.
