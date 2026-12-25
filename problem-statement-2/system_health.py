#!/usr/bin/env python3
"""Linux system health monitor. Exit code: 0 = healthy, 1 = threshold exceeded."""
import argparse
import logging
import os
import shutil
import subprocess
import sys
import time


def cpu_percent(interval=1.0):
    def sample():
        with open("/proc/stat") as f:
            v = [int(x) for x in f.readline().split()[1:9]]
        return sum(v), v[3] + v[4]  # total, idle + iowait

    total1, idle1 = sample()
    time.sleep(interval)
    total2, idle2 = sample()
    total = total2 - total1
    return 100 * (1 - (idle2 - idle1) / total) if total else 0.0


def memory_percent():
    with open("/proc/meminfo") as f:
        info = {line.split(":")[0]: int(line.split()[1]) for line in f}
    return 100 * (1 - info["MemAvailable"] / info["MemTotal"])


def process_count():
    return sum(name.isdigit() for name in os.listdir("/proc"))


def top_processes():
    return subprocess.run(
        ["ps", "-eo", "pid,comm,%cpu,%mem", "--sort=-%cpu"],
        capture_output=True, text=True, check=True,
    ).stdout.splitlines()[:6]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cpu", type=float, default=80)
    p.add_argument("--memory", type=float, default=80)
    p.add_argument("--disk", type=float, default=80)
    p.add_argument("--processes", type=int, default=500)
    p.add_argument("--path", default="/", help="filesystem to check")
    p.add_argument("--log", default="system_health.log")
    args = p.parse_args()

    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.StreamHandler(), logging.FileHandler(args.log)],
    )

    disk = shutil.disk_usage(args.path)
    checks = [
        ("CPU usage %", cpu_percent(), args.cpu),
        ("Memory usage %", memory_percent(), args.memory),
        (f"Disk usage % ({args.path})", 100 * disk.used / (disk.used + disk.free), args.disk),
        ("Running processes", process_count(), args.processes),
    ]

    alert = False
    for name, value, limit in checks:
        if value > limit:
            alert = True
            logging.warning("ALERT %s: %.1f (threshold %s)", name, value, limit)
        else:
            logging.info("OK %s: %.1f (threshold %s)", name, value, limit)

    if alert:
        logging.info("Top processes by CPU:\n%s", "\n".join(top_processes()))
    return 1 if alert else 0


if __name__ == "__main__":
    sys.exit(main())
