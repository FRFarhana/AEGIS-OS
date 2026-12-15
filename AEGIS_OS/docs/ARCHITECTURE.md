# AEGIS OS 3.0 Architecture

AEGIS OS is a local, educational user-space platform. It is not a custom kernel or bootable OS.

## Runtime architecture
1. `SystemMonitor` reads host telemetry with psutil.
2. `AnomalyDetector` combines explicit resource thresholds with a rolling median/MAD anomaly signal.
3. `storage.py` persists bounded telemetry, incidents and SHA-256 file baselines in SQLite.
4. `server.py` exposes local FastAPI endpoints for telemetry, diagnostics, simulators, security checks, backup and export.
5. `static/` contains the responsive browser dashboard and interactive forms.
6. `os_lab.py` implements pure educational algorithms; it never invokes host process, disk, or kernel control APIs.
7. `lab.py` launches only AEGIS's own capped demonstration workload.

## Algorithm boundaries
- CPU scheduler models are discrete-time calculations over user-supplied process descriptors.
- Page replacement models a finite frame list and a page-reference string.
- Banker's algorithm evaluates the supplied allocation, maximum and available matrices.
- Disk schedulers calculate logical head movement over a supplied request queue.
- File allocation models logical disk blocks and does not touch physical storage.

## Persistence and integrity
- SQLite database at `data/aegis.db`, created at first launch.
- Retention: 5,000 metric samples and 500 incidents.
- SHA-256 baselines are stored for files under `watched/` only.
- Integrity scan limits: 100 files, 10 MB per file; symbolic links are skipped.
- Database backup endpoint exports a consistent SQLite snapshot.

## Safety principles
- Bind the web server to loopback (`127.0.0.1`) by default.
- Do not run as administrator/root unless necessary for telemetry visibility.
- Do not terminate arbitrary processes or change host scheduling, partitions, or kernel settings.
- Treat anomaly and integrity results as signals for human investigation.
