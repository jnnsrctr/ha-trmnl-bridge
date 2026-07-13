import hashlib
import json
import logging
import os
import time

import yaml

import trmnl
from ha import HAClient
from payload import build_payload

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("main")

CONFIG_PATH = os.environ.get("CONFIG_PATH", "/config/config.yaml")


def data_hash(mv: dict) -> str:
    """Hash merge variables, ignoring volatile keys like the timestamp."""
    stable = {k: v for k, v in mv.items() if k not in ("updated",)}
    return hashlib.sha256(json.dumps(stable, sort_keys=True).encode()).hexdigest()


def main():
    with open(CONFIG_PATH) as f:
        cfg = yaml.safe_load(f)

    ha = HAClient(os.environ["HA_URL"], os.environ["HA_TOKEN"])
    webhook_url = os.environ["TRMNL_WEBHOOK_URL"]
    max_bytes = int(os.environ.get("TRMNL_MAX_BYTES", "2000"))  # 5000 on TRMNL+
    interval = int(cfg.get("interval_minutes", 15)) * 60

    last_hash = None
    while True:
        try:
            mv = build_payload(ha, cfg)
            h = data_hash(mv)
            if h != last_hash:
                trmnl.push(webhook_url, mv, max_bytes=max_bytes)
                last_hash = h
                log.info("pushed update")
            else:
                log.info("data unchanged, skipping push")
        except Exception:
            log.exception("cycle failed")
        time.sleep(interval)


if __name__ == "__main__":
    main()
