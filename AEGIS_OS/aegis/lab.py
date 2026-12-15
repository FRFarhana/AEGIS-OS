import subprocess, sys, os, signal, time
from pathlib import Path

class LabController:
    def __init__(self):
        self.process = None

    def status(self):
        return {"running": bool(self.process and self.process.poll() is None),
                "pid": self.process.pid if self.process and self.process.poll() is None else None}

    def start(self, cap_mb=128):
        if self.status()["running"]:
            return self.status()
        cap_mb = max(16, min(int(cap_mb), 256))
        script = Path(__file__).with_name("workload.py")
        self.process = subprocess.Popen(
            [sys.executable, str(script), str(cap_mb)],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
        )
        time.sleep(0.2)
        return self.status()

    def stop(self):
        if self.status()["running"]:
            self.process.terminate()
            try:
                self.process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.process.kill()
        return self.status()
