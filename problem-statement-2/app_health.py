#!/usr/bin/env python3
"""Application health checker. Exit code: 0 = UP, 1 = DOWN."""
import argparse
import http.client
import logging
import ssl
import sys
import time
import urllib.error
import urllib.request


def check(url, timeout, context):
    """Return (is_up, detail)."""
    start = time.monotonic()
    try:
        with urllib.request.urlopen(url, timeout=timeout, context=context) as r:
            status = r.status
    except urllib.error.HTTPError as e:  # 4xx / 5xx
        return False, f"HTTP {e.code}"
    except (OSError, http.client.HTTPException) as e:  # DNS, refused, timeout, TLS
        return False, str(getattr(e, "reason", e))
    ms = (time.monotonic() - start) * 1000
    return 200 <= status < 400, f"HTTP {status} in {ms:.0f} ms"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("url")
    p.add_argument("--timeout", type=float, default=5)
    p.add_argument("--retries", type=int, default=3, help="attempts before DOWN")
    p.add_argument("--interval", type=float, default=0, help="repeat every N seconds")
    p.add_argument("--cacert", help="CA file for a self-signed certificate")
    p.add_argument("--log", default="app_health.log")
    args = p.parse_args()

    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.StreamHandler(), logging.FileHandler(args.log)],
    )
    context = ssl.create_default_context(cafile=args.cacert)

    while True:
        for attempt in range(max(1, args.retries)):
            up, detail = check(args.url, args.timeout, context)
            if up:
                break
            if attempt < args.retries - 1:
                time.sleep(1)
        log = logging.info if up else logging.error
        log("%s %s (%s)", "UP" if up else "DOWN", args.url, detail)
        if not args.interval:
            return 0 if up else 1
        time.sleep(args.interval)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
