# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.1.0] - 2026-07-13

Initial release.

### Added

- Poll loop that reads Home Assistant sensors via the REST API and pushes a
  compact `merge_variables` JSON payload to a TRMNL Private Plugin webhook
  (`app/main.py`, `app/ha.py`, `app/trmnl.py`).
- Hash-based change detection so unchanged data doesn't trigger a push,
  keeping pushes under TRMNL's rate limit.
- Payload builder (`app/payload.py`) supporting:
  - `rooms` — per-room temperature and optional humidity.
  - `weather` — current condition/temperature plus a short multi-day
    forecast, with an optional separate forecast entity.
  - `sensors` — extra flat numeric values (e.g. outdoor temperature).
  - `text_sensors` — extra flat raw-string values for status/notification
    rows (dishwasher, laundry, trash day, print ETA).
- Bundled Liquid/HTML template (`trmnl/template.html`) rendering rooms,
  current weather + forecast bar, and a status list that hides empty rows.
- Payload size logging/warning against the 2kb (free) / 5kb (TRMNL+) budget.
- Docker Compose setup for running the bridge as a long-lived container.
