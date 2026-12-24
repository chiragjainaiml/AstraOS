import time
from pathlib import Path
import psutil

_BOOT_TIME = psutil.boot_time()
_LAST_NET = None

def get_system_snapshot():
    global _LAST_NET
    cpu = psutil.cpu_percent(interval=None)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage(Path.home().anchor or str(Path.home()))
    battery = psutil.sensors_battery()
    net = psutil.net_io_counters()
    now = time.monotonic()
    up = down = 0.0
    if _LAST_NET:
        old_time, old_sent, old_recv = _LAST_NET
        elapsed = max(now - old_time, .001)
        up = max(0, net.bytes_sent-old_sent) / elapsed
        down = max(0, net.bytes_recv-old_recv) / elapsed
    _LAST_NET = (now, net.bytes_sent, net.bytes_recv)
    return {
        "cpu_percent": float(cpu), "cpu_cores": psutil.cpu_count(logical=True) or 0,
        "memory_percent": float(memory.percent), "memory_used_gb": memory.used/1024**3,
        "memory_total_gb": memory.total/1024**3, "disk_percent": float(disk.percent),
        "disk_used_gb": disk.used/1024**3, "disk_total_gb": disk.total/1024**3,
        "battery_percent": None if battery is None else float(battery.percent),
        "battery_plugged": None if battery is None else battery.power_plugged,
        "upload_bytes_per_sec": up, "download_bytes_per_sec": down,
        "uptime_seconds": max(0, int(time.time()-_BOOT_TIME)),
    }

def get_top_processes(limit=8):
    if not isinstance(limit, int) or limit < 1:
        raise ValueError("limit must be a positive integer")
    result = []
    for proc in psutil.process_iter(["pid", "name", "memory_percent"]):
        try:
            info = proc.info
            result.append({"pid": int(info.get("pid") or 0),
                           "name": str(info.get("name") or "Unknown"),
                           "memory_percent": float(info.get("memory_percent") or 0)})
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue
    return sorted(result, key=lambda x: x["memory_percent"], reverse=True)[:limit]
