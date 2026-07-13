import logging
from datetime import datetime

from ha import HAClient

log = logging.getLogger("payload")


def _num(value, ndigits=1):
    """Round to n digits; ints stay ints. Returns None for unavailable/unknown."""
    try:
        f = round(float(value), ndigits)
        return int(f) if ndigits == 0 else f
    except (TypeError, ValueError):
        return None


def build_payload(ha: HAClient, cfg: dict) -> dict:
    """Build compact merge variables. Short keys on purpose: 2kb webhook budget."""
    mv = {"updated": datetime.now().strftime("%H:%M")}

    # Rooms: [{n: name, t: temp, h: humidity}]
    rooms = []
    for r in cfg.get("rooms", []):
        item = {"n": r["name"], "t": _num(ha.state_value(r["temp"]))}
        if r.get("humidity"):
            item["h"] = _num(ha.state_value(r["humidity"]), 0)
        rooms.append(item)
    if rooms:
        mv["rooms"] = rooms

    # Weather: current condition + slim forecast (may come from separate entities)
    w = cfg.get("weather")
    if w:
        st = ha.state(w["entity"])
        mv["now"] = {
            "c": st["state"],
            "t": _num(st["attributes"].get("temperature")),
        }

        forecast_entity = w.get("forecast_entity", w["entity"])
        try:
            fc = ha.forecast(forecast_entity, w.get("type", "daily"))[: w.get("days", 4)]
            mv["fc"] = [
                {
                    "d": datetime.fromisoformat(f["datetime"]).strftime("%a"),
                    "c": f.get("condition"),
                    "hi": _num(f.get("temperature"), 0),
                    "lo": _num(f.get("templow"), 0),
                    "p": _num(f.get("precipitation_probability"), 0),
                }
                for f in fc
            ]
        except Exception:
            log.warning("forecast fetch failed for %s, omitting forecast", forecast_entity, exc_info=True)

    # Extra single-value sensors: {key: value} (numeric)
    for key, entity in cfg.get("sensors", {}).items():
        mv[key] = _num(ha.state_value(entity))

    # Extra single-value sensors: {key: value} (raw string - statuses, timestamps, etc.)
    for key, entity in cfg.get("text_sensors", {}).items():
        mv[key] = ha.state_value(entity)

    return mv
