# Problem Statement 2

Python 3, standard library only. Linux.

## System health monitor
    python3 system_health.py
    python3 system_health.py --cpu 90 --memory 85 --disk 90 --processes 600
Alerts go to the console and `system_health.log`. Exit code 1 means an alert.

## Application health checker
    python3 app_health.py https://github.com
    python3 app_health.py https://wisecow.local:8443 --cacert wisecow.crt --interval 30
2xx/3xx is UP; 4xx, 5xx, timeouts and connection or TLS errors are DOWN.
Results go to the console and `app_health.log`.
