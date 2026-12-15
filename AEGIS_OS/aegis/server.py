from collections import deque
from pathlib import Path
from threading import Lock
import csv, io
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from .monitor import SystemMonitor
from .detector import AnomalyDetector
from .lab import LabController
from . import storage

ROOT = Path(__file__).resolve().parent.parent
app = FastAPI(title="AEGIS OS", version="3.0.0", docs_url="/api/docs")
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")
monitor, detector, lab = SystemMonitor(), AnomalyDetector(), LabController()
history, incidents, lock = deque(maxlen=240), deque(maxlen=100), Lock()

@app.on_event("startup")
def startup():
    storage.initialize()
    history.extend(storage.recent_metrics(240))
    incidents.extend(storage.recent_incidents(100))

@app.get("/", response_class=HTMLResponse)
def home(): return (ROOT / "static" / "index.html").read_text(encoding="utf-8")

@app.get("/api/health")
def health(): return {"status":"online", "name":"AEGIS OS", "version":"3.0.0", "lab":lab.status()}

@app.get("/api/snapshot")
def get_snapshot():
    data = monitor.snapshot()
    with lock:
        history.append(data); storage.save_snapshot(data)
        new_items = detector.evaluate(data)
        for item in new_items: incidents.appendleft(item)
        storage.save_incidents(new_items)
        data["incident_count"] = len(incidents)
    data["lab"] = lab.status()
    return data

@app.get("/api/history")
def get_history(): return list(history)
@app.get("/api/processes")
def get_processes(): return monitor.processes()
@app.get("/api/incidents")
def get_incidents(): return list(incidents)
@app.get("/api/diagnostics")
def get_diagnostics():
    result = storage.diagnostics()
    result.update({"api":"online", "monitor":"online", "detector":"adaptive-statistical + safety thresholds", "platform":monitor.snapshot()["platform"]})
    return result

@app.post("/api/lab/start")
def start_lab():
    try: return {"ok":True, **lab.start(128)}
    except Exception as exc: return JSONResponse(status_code=500, content={"ok":False,"error":str(exc)})
@app.post("/api/lab/stop")
def stop_lab(): return {"ok":True, **lab.stop()}

@app.get("/api/export.csv")
def export_csv():
    output=io.StringIO(); fields=["timestamp","cpu_percent","memory_percent","memory_used_gb","memory_total_gb","disk_percent","process_count"]
    writer=csv.DictWriter(output, fieldnames=fields); writer.writeheader(); writer.writerows([{k:row.get(k) for k in fields} for row in history]); output.seek(0)
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv", headers={"Content-Disposition":"attachment; filename=aegis-v2-monitoring-history.csv"})

# AEGIS OS 3.0: educational OS algorithm laboratories (simulation-only)
from fastapi import Body, HTTPException
from . import os_lab

@app.get('/api/network')
def network_stats():
    n=__import__('psutil').net_io_counters()
    return {'bytes_sent':n.bytes_sent,'bytes_recv':n.bytes_recv,'packets_sent':n.packets_sent,'packets_recv':n.packets_recv,'connections':len(__import__('psutil').net_connections(kind='inet')) if hasattr(__import__('psutil'),'net_connections') else None}

@app.get('/api/io')
def io_stats():
    p=__import__('psutil'); d=p.disk_io_counters()
    return {'read_bytes':d.read_bytes if d else 0,'write_bytes':d.write_bytes if d else 0,'read_count':d.read_count if d else 0,'write_count':d.write_count if d else 0}

def _run_lab(fn, payload):
    try: return fn(payload)
    except (ValueError, TypeError, KeyError) as exc: raise HTTPException(status_code=400, detail=str(exc))

@app.post('/api/lab/cpu-schedule')
def lab_cpu_schedule(payload: dict = Body(...)): return _run_lab(os_lab.cpu_schedule,payload)
@app.post('/api/lab/page-replacement')
def lab_page_replacement(payload: dict = Body(...)): return _run_lab(os_lab.page_replacement,payload)
@app.post('/api/lab/banker')
def lab_banker(payload: dict = Body(...)): return _run_lab(os_lab.banker,payload)
@app.post('/api/lab/disk-schedule')
def lab_disk_schedule(payload: dict = Body(...)): return _run_lab(os_lab.disk_schedule,payload)
@app.post('/api/lab/file-allocation')
def lab_file_allocation(payload: dict = Body(...)): return _run_lab(os_lab.file_allocation,payload)

@app.get('/api/system-details')
def system_details():
    import psutil, platform
    boot=psutil.boot_time(); cpu=psutil.cpu_count(logical=False); logical=psutil.cpu_count(logical=True)
    return {'hostname':platform.node(),'system':platform.system(),'release':platform.release(),'version':platform.version(),'machine':platform.machine(),'processor':platform.processor(),'physical_cores':cpu,'logical_cores':logical,'python':platform.python_version(),'boot_time':boot,'users':[u.name for u in psutil.users()]}

# Read-only file integrity monitoring is restricted to the project's watched/ folder.
import hashlib
from pathlib import Path as _Path
WATCHED_DIR = ROOT / 'watched'
WATCHED_DIR.mkdir(exist_ok=True)

@app.get('/api/security/baseline')
def security_baseline():
    return storage.get_integrity_baseline()

def _watched_files():
    rows=[]
    for path in WATCHED_DIR.rglob('*'):
        if path.is_file() and not path.is_symlink():
            if path.stat().st_size > 10*1024*1024: continue
            digest=hashlib.sha256(path.read_bytes()).hexdigest()
            rows.append((str(path.relative_to(WATCHED_DIR)),digest,path.stat().st_size,path.stat().st_mtime))
            if len(rows)>=100: break
    return rows

@app.post('/api/security/baseline')
def create_security_baseline():
    rows=_watched_files(); storage.save_integrity_baseline(rows)
    return {'files_baselined':len(rows),'message':'Read-only SHA-256 baseline saved for watched/ files.'}

@app.get('/api/security/verify')
def verify_security_baseline():
    baseline={x['path']:x for x in storage.get_integrity_baseline()}; current={x[0]:x for x in _watched_files()}
    changed=[]; missing=[]; added=[]
    for name,old in baseline.items():
        if name not in current: missing.append(name)
        elif old['sha256']!=current[name][1]: changed.append(name)
    for name in current:
        if name not in baseline: added.append(name)
    return {'status':'clean' if not (changed or missing or added) else 'changes_detected','checked':len(baseline),'changed':changed,'missing':missing,'added':added,'note':'Integrity differences are investigation signals, not proof of malicious activity.'}

@app.get('/api/backup')
def backup_database():
    import sqlite3, tempfile, os
    source=sqlite3.connect(str(storage.DB_PATH))
    try:
        with tempfile.NamedTemporaryFile(suffix='.sqlite3', delete=False) as tmp: temp_path=tmp.name
        target=sqlite3.connect(temp_path)
        try: source.backup(target)
        finally: target.close()
        with open(temp_path,'rb') as handle: payload=handle.read()
    finally:
        source.close()
        try: os.unlink(temp_path)
        except (OSError, UnboundLocalError): pass
    return StreamingResponse(iter([payload]),media_type='application/octet-stream',headers={'Content-Disposition':'attachment; filename=aegis-backup.sqlite3'})

@app.get('/api/power')
def power_status():
    import psutil
    try: b=psutil.sensors_battery() if hasattr(psutil,'sensors_battery') else None
    except (OSError, RuntimeError): b=None
    return {'available':b is not None,'percent':round(b.percent,1) if b else None,'plugged':b.power_plugged if b else None,'seconds_left':b.secsleft if b else None}
