from collections import deque
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from statistics import median
from typing import Deque, Dict, List
import uuid

@dataclass
class Incident:
    id: str
    timestamp: str
    severity: str
    title: str
    detail: str
    recommendation: str
    metric: str
    value: float

class AnomalyDetector:
    """Explainable adaptive detector using rolling median and MAD, plus safety thresholds."""
    def __init__(self, window: int = 20):
        self.window = window
        self.samples: Dict[str, Deque[float]] = {"memory": deque(maxlen=window), "cpu": deque(maxlen=window)}
        self.last_signature = {}

    def evaluate(self, snapshot: dict) -> List[dict]:
        alerts = []
        now = datetime.now(timezone.utc).isoformat()
        mem, cpu = float(snapshot.get("memory_percent", 0)), float(snapshot.get("cpu_percent", 0))
        self.samples["memory"].append(mem); self.samples["cpu"].append(cpu)
        def add(severity, title, detail, recommendation, metric, value):
            signature = (title, round(value))
            if self.last_signature.get(title) == signature: return
            self.last_signature[title] = signature
            alerts.append(asdict(Incident("AG-" + uuid.uuid4().hex[:10].upper(), now, severity, title, detail, recommendation, metric, round(value, 1))))
        if mem >= 92:
            add("critical", "Critical memory pressure", f"Physical memory utilization is {mem:.1f}%, leaving little headroom.", "Inspect memory-heavy processes and save work before closing applications.", "memory", mem)
        elif mem >= 82:
            add("warning", "High memory utilization", f"Physical memory utilization reached {mem:.1f}%.", "Review memory-heavy processes and reduce workload if appropriate.", "memory", mem)
        if cpu >= 92:
            add("warning", "Very high CPU utilization", f"CPU utilization is {cpu:.1f}%.", "Inspect CPU-heavy processes and verify that the workload is expected.", "cpu", cpu)
        # Adaptive baseline: only activate after enough observations to avoid noisy startup alerts.
        for key, value in (("memory", mem), ("cpu", cpu)):
            vals = list(self.samples[key])
            if len(vals) >= 10:
                baseline = vals[:-1]
                center = median(baseline)
                mad = median([abs(x-center) for x in baseline])
                robust_sigma = max(1.0, 1.4826 * mad)
                deviation = value - center
                if deviation >= max(12.0, 3.5 * robust_sigma):
                    add("warning", f"Unusual {key} activity", f"{key.upper()} is {deviation:.1f} percentage points above its recent median ({center:.1f}%).", "Check whether a new workload explains this change; this statistical signal is not a diagnosis.", key + "_anomaly", deviation)
        vals = list(self.samples["memory"])
        if len(vals) >= 5 and all(vals[i] > vals[i-1] for i in range(1, len(vals))):
            growth = vals[-1] - vals[0]
            if growth >= 5:
                add("warning", "Rising memory trend", f"Memory increased by {growth:.1f} percentage points across {len(vals)} samples.", "Observe process-level memory over a longer interval. A rising trend alone does not prove a leak.", "memory_trend", growth)
        return alerts
