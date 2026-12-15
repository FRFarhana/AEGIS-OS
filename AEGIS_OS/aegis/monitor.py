import os
import platform
import shutil
import time
from datetime import datetime, timezone
import psutil

class SystemMonitor:
    def __init__(self):
        self.started = time.time()
        self._last_cpu = None

    def snapshot(self):
        vm = psutil.virtual_memory()
        disk = psutil.disk_usage(os.path.abspath(os.sep))
        cpu = psutil.cpu_percent(interval=0.15)
        try:
            load = os.getloadavg()
            load_avg = [round(x, 2) for x in load]
        except (AttributeError, OSError):
            load_avg = None
        try:
            boot_time = datetime.fromtimestamp(psutil.boot_time(), timezone.utc).isoformat()
        except Exception:
            boot_time = None
        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "cpu_percent": round(cpu, 1),
            "memory_percent": round(vm.percent, 1),
            "memory_used_gb": round(vm.used / (1024**3), 2),
            "memory_total_gb": round(vm.total / (1024**3), 2),
            "memory_available_gb": round(vm.available / (1024**3), 2),
            "disk_percent": round(disk.percent, 1),
            "disk_used_gb": round(disk.used / (1024**3), 2),
            "disk_total_gb": round(disk.total / (1024**3), 2),
            "process_count": len(psutil.pids()),
            "uptime_seconds": int(time.time() - psutil.boot_time()),
            "platform": f"{platform.system()} {platform.release()}",
            "architecture": platform.machine(),
            "load_average": load_avg,
            "boot_time": boot_time,
        }

    def processes(self, limit=40):
        rows = []
        for p in psutil.process_iter(["pid", "name", "username", "status", "memory_info", "cpu_percent"]):
            try:
                info = p.info
                mem = info.get("memory_info")
                rows.append({
                    "pid": info.get("pid"),
                    "name": info.get("name") or "Unknown",
                    "user": info.get("username") or "—",
                    "status": info.get("status") or "unknown",
                    "memory_mb": round(mem.rss / (1024**2), 1) if mem else 0,
                    "cpu_percent": round(info.get("cpu_percent") or 0, 1),
                    "risk_score": min(100, round((min(mem.rss / (1024**3), 8) * 8 if mem else 0) + min((info.get("cpu_percent") or 0) * 0.45, 45) + (15 if info.get("status") == psutil.STATUS_ZOMBIE else 0), 1)),
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        return sorted(rows, key=lambda x: (x["memory_mb"], x["cpu_percent"]), reverse=True)[:limit]
