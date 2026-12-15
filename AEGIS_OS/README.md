# AEGIS OS 3.0
### Advanced Operating System Intelligence & Management Platform

AEGIS OS is an educational **user-space OS monitoring and algorithm-simulation platform**. It combines live telemetry from the computer running it with interactive simulations of classic Operating Systems algorithms.

> **Important scope statement:** AEGIS is not a bootable operating system and does not contain a custom kernel. Its algorithm labs are simulations, not the host OS scheduler or disk controller. It does not claim autonomous AI or autonomous recovery. Real-host monitoring is read-only except for AEGIS's own bounded demo workload and its local SQLite database.

## What's new in 3.0

### Live host monitoring and intelligence
- CPU, RAM, disk, uptime, platform and process count telemetry.
- Process inventory with PID, username, status, CPU, resident memory and heuristic risk score.
- Adaptive statistical anomaly detection using rolling median and median absolute deviation (MAD), plus safety thresholds.
- Explainable incidents and human-readable recommendations.
- SQLite persistence for up to 5,000 metrics and 500 incidents.
- CSV telemetry export and diagnostics.
- Controlled memory-growth Recovery Lab (maximum 128 MB); only its own child process can be stopped.

### OS algorithm laboratories
- **CPU scheduling:** FCFS, non-preemptive SJF, SRTF, Priority (lower number first), Round Robin. Reports completion, turnaround, waiting and response times, averages and execution timeline.
- **Memory management:** FIFO, LRU and Optimal page replacement. Reports each frame state, hit/fault, evictions, total faults and fault rate.
- **Deadlock avoidance:** Banker's algorithm with Need matrix, safe/unsafe result and safe sequence.
- **Disk scheduling:** FCFS, SSTF, SCAN, C-SCAN, LOOK and C-LOOK with request order and total/average head movement.
- **File allocation:** Contiguous, Linked and Indexed allocation simulations with block maps, free blocks and fragmentation estimate.

### System services
- Aggregate network byte/packet counters and disk I/O totals (no packet capture).
- Host runtime and hardware details.
- **File integrity monitor:** SHA-256 baseline and verification, restricted to the project `watched/` directory. Read-only; maximum 100 files and 10 MB per file.
- SQLite database backup download.

## Quick start — Windows
1. Extract the ZIP.
2. Open the extracted `AEGIS_OS` folder.
3. Double-click `start_windows.bat` and allow the first-time dependency installation to finish.
4. Open **http://127.0.0.1:8765**.

The script creates a local `.venv` and installs dependencies. Python 3.10 or newer is recommended.

## Linux
```bash
chmod +x start_linux.sh
./start_linux.sh
```
Then open `http://127.0.0.1:8765`.

## Manual setup
```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Windows CMD: .venv\Scripts\activate.bat
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py
```

## Suggested demonstration
1. Overview: show live CPU, memory, disk and trend chart.
2. Processes: inspect host process inventory and explain that risk score is a heuristic.
3. OS Algorithm Labs: run CPU scheduling with the same processes under FCFS, SJF and Round Robin; compare averages.
4. Memory lab: compare FIFO, LRU and Optimal using the same reference string.
5. Deadlock: run the included Banker's example and explain the safe sequence.
6. Disk lab: compare SSTF, SCAN and C-SCAN head movement.
7. File allocation: compare contiguous, linked and indexed block maps.
8. Recovery Lab: start the capped demo workload, observe memory telemetry, then stop it.
9. Security Center: create a baseline for sample files in `watched/`, edit a sample file, and verify the reported difference.
10. Network & I/O: inspect aggregate host counters; Diagnostics: inspect SQLite; export CSV and download a database backup.

## API reference
Interactive API documentation is available at `http://127.0.0.1:8765/api/docs`.

| Endpoint | Purpose |
|---|---|
| `GET /api/health` | Service health and recovery lab status |
| `GET /api/snapshot`, `/api/history` | Live and historical telemetry |
| `GET /api/processes`, `/api/incidents` | Process inventory and incident feed |
| `GET /api/diagnostics` | Monitoring/database diagnostics |
| `POST /api/lab/start`, `POST /api/lab/stop` | Start/stop AEGIS's bounded demo workload |
| `POST /api/lab/cpu-schedule` | CPU scheduling simulation |
| `POST /api/lab/page-replacement` | Page replacement simulation |
| `POST /api/lab/banker` | Banker's algorithm |
| `POST /api/lab/disk-schedule` | Disk scheduling simulation |
| `POST /api/lab/file-allocation` | File allocation simulation |
| `GET /api/network`, `GET /api/io`, `GET /api/system-details` | Aggregate host telemetry |
| `POST /api/security/baseline`, `GET /api/security/verify` | Watched-folder integrity baseline and verification |
| `GET /api/backup`, `GET /api/export.csv` | SQLite backup and CSV telemetry export |

## Project structure
```text
AEGIS_OS/
├── aegis/             # FastAPI, monitor, detector, SQLite, safe simulators
├── static/            # Responsive dashboard UI
├── tests/             # Unit tests for detector, storage and algorithms
├── docs/              # Architecture, algorithms, test plan and defense guide
├── watched/           # Safe sample folder for file-integrity demonstrations
├── data/              # Created automatically; local SQLite database
├── run.py
├── requirements.txt
├── start_windows.bat
└── start_linux.sh
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Limitations and safety
- Adaptive detection is statistical, not a trained ML model. Signals are not diagnoses.
- Process risk is a prioritization heuristic, not a security verdict.
- Process visibility depends on operating-system permissions.
- OS labs are educational simulations; they do not control actual kernel scheduling, physical memory allocation, disk heads or filesystem structures.
- File integrity scanning is deliberately confined to `watched/`; it does not scan the whole computer.
- Network view uses aggregate counters, not packet inspection or traffic attribution.
- AEGIS does not terminate arbitrary processes, restart services, change kernel settings, format disks, or perform autonomous recovery.
- User/session management, real kernel scheduling, trained predictive ML, eBPF/PSI/cgroups integration and production-grade endpoint security are not implemented.

## Technology
Python · FastAPI · Uvicorn · psutil · SQLite · HTML · CSS · JavaScript
