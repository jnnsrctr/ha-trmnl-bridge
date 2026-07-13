import requests


class HAClient:
    """Minimal Home Assistant REST API client."""

    def __init__(self, base_url: str, token: str):
        self.base = base_url.rstrip("/")
        self.s = requests.Session()
        self.s.headers.update({"Authorization": f"Bearer {token}"})

    def state(self, entity_id: str) -> dict:
        r = self.s.get(f"{self.base}/api/states/{entity_id}", timeout=10)
        r.raise_for_status()
        return r.json()

    def state_value(self, entity_id: str) -> str:
        return self.state(entity_id)["state"]

    def forecast(self, entity_id: str, type_: str = "daily") -> list[dict]:
        """Call weather.get_forecasts and return the forecast list."""
        r = self.s.post(
            f"{self.base}/api/services/weather/get_forecasts?return_response",
            json={"entity_id": entity_id, "type": type_},
            timeout=10,
        )
        r.raise_for_status()
        return r.json()["service_response"][entity_id]["forecast"]
