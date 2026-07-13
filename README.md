# ha-trmnl-bridge

Pushes Home Assistant data (room temps/humidity, weather + forecast, extra
sensors, and status notifications like "dishwasher done") to a
[TRMNL](https://trmnl.com) e-ink display. Home Assistant only supplies raw
data; the display layout is a Liquid/HTML template rendered by TRMNL itself.

## How it works

```
Home Assistant (REST API)  --poll-->  bridge (this repo)  --webhook push-->  TRMNL
```

The bridge polls HA on an interval, builds a compact JSON payload
(`merge_variables`), and POSTs it to a TRMNL Private Plugin webhook. TRMNL
renders that JSON into the screen using the Liquid template in
[`trmnl/template.html`](trmnl/template.html). A hash check skips pushes when
nothing changed, so you stay under TRMNL's rate limit.

## 1. Create the TRMNL Private Plugin

1. In the TRMNL dashboard: **Plugins → Private Plugin → Add New**.
2. Set **Strategy** to `Webhook`.
3. Save it — TRMNL generates a **Plugin UUID**. Your webhook URL is:
   `https://trmnl.com/api/custom_plugins/<PLUGIN-UUID>`
4. The Markup Editor's preview only renders variables it has actually
   *received* — there's no manual "paste test JSON" field. Send one real
   test push to your webhook URL with `curl` (sample payload below), then
   open the plugin's **Markup Editor**, paste in the contents of
   [`trmnl/template.html`](trmnl/template.html), and the preview should
   render using that data (check the "Your Variables" dropdown to confirm
   it picked it up).
5. Add the plugin to a **Playlist** so it shows up on your device's rotation.

Sample payload — swap in your real webhook URL:

```bash
curl -X POST "https://trmnl.com/api/custom_plugins/<PLUGIN-UUID>" \
  -H "Content-Type: application/json" \
  -d '{"merge_variables": <paste the JSON below>}'
```

```json
{
  "updated": "14:32",
  "rooms": [
    { "n": "Wohnzimmer", "t": 21.4, "h": 48 },
    { "n": "Schlafzimmer", "t": 19.8, "h": 52 },
    { "n": "Büro", "t": 22.1 }
  ],
  "now": { "c": "partlycloudy", "t": 18.2 },
  "fc": [
    { "d": "Mon", "c": "sunny", "hi": 24, "lo": 14, "p": 0 },
    { "d": "Tue", "c": "rainy", "hi": 19, "lo": 12, "p": 70 },
    { "d": "Wed", "c": "cloudy", "hi": 20, "lo": 13, "p": 20 },
    { "d": "Thu", "c": "sunny", "hi": 23, "lo": 15, "p": 10 }
  ],
  "out_t": 17.6,
  "dishwasher": "done",
  "laundry_done": "on",
  "trash_today": "Paper",
  "print_eta": "2026-07-13T18:45:00"
}
```

## 2. Create a Home Assistant long-lived access token

**Profile → Security → Long-Lived Access Tokens → Create Token**. Copy it —
you won't see it again.

## 3. Configure the bridge

```bash
cp .env.example .env
```

Fill in `.env`:

- `HA_URL` — e.g. `http://homeassistant.local:8123`
- `HA_TOKEN` — the long-lived token from step 2
- `TRMNL_WEBHOOK_URL` — the URL from step 1
- `TRMNL_MAX_BYTES` — leave commented out (2000) unless you're on TRMNL+ (then 5000)

Edit [`config.yaml`](config.yaml) to match your entities:

- `rooms` — temp sensor + optional humidity sensor per room.
- `weather` — current-conditions entity, plus an optional separate
  `forecast_entity` for the `get_forecasts` service call (often the same
  entity, but not always).
- `sensors` — extra flat numeric values, e.g. outdoor temperature.
- `text_sensors` — extra flat raw-string values, for status/notification rows
  (dishwasher done, laundry done, trash day, print ETA, etc.). The bundled
  template renders any of `dishwasher`, `laundry_done`, `trash_today`,
  `print_eta`, `dishwasher_eta`, `laundry_eta` it finds and hides the ones
  that are empty/unknown/off — you're free to rename or add keys, just update
  the template to match.

Keep `interval_minutes` at 15+ — TRMNL's free tier allows 12 webhook pushes/hour,
so anything under 5 min risks 429s.

## 4. Run it

```bash
docker compose up -d --build
docker compose logs -f
```

You should see `pushed update` on the first cycle, then `data unchanged,
skipping push` on subsequent cycles until a value actually changes.

## Notes

- Payload is capped at 2kb (free) / 5kb (TRMNL+), measured on the
  `merge_variables` JSON — the bridge logs the size and warns if you're over.
- Keys in the payload are deliberately short (`n`, `t`, `h`, `c`, `fc`, `hi`,
  `lo`, `p`) to leave headroom in that budget.
- To change what's on screen, edit `trmnl/template.html` in the TRMNL Markup
  Editor — no bridge changes needed unless you're adding new data fields.
- The status list is hidden per-row when its value is empty/`unknown`/
  `unavailable` (or `off` for the dishwasher), and the whole block shows
  "ALL CLEAR" when nothing's pending.

See [CHANGELOG.md](CHANGELOG.md) for release history.
