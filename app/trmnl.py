import json
import logging

import requests

log = logging.getLogger("trmnl")


def push(webhook_url: str, merge_variables: dict, max_bytes: int = 2000):
    """POST merge variables to a TRMNL private plugin webhook.

    Rate limit: 12/hr (30/hr TRMNL+). Payload limit: 2kb (5kb TRMNL+),
    measured on the merge_variables JSON.
    """
    mv_json = json.dumps(merge_variables, separators=(",", ":"))
    size = len(mv_json.encode())
    if size > max_bytes:
        log.warning("merge_variables is %d bytes (limit %d) - trim the payload", size, max_bytes)
    else:
        log.info("payload size: %d/%d bytes", size, max_bytes)

    r = requests.post(
        webhook_url,
        data=json.dumps({"merge_variables": merge_variables}, separators=(",", ":")),
        headers={"Content-Type": "application/json"},
        timeout=15,
    )
    if r.status_code == 429:
        log.warning("rate limited by TRMNL (429) - increase interval_minutes")
    r.raise_for_status()
