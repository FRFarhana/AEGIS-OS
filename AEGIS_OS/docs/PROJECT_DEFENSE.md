# AEGIS OS 3.0 — Project Defense Guide

## Project statement
AEGIS OS is an educational operating-system intelligence and management platform. It combines real, read-only host telemetry with interactive simulations of core OS algorithms.

## Demonstrable contributions
- Live system and process telemetry with bounded SQLite history.
- Explainable adaptive statistical anomaly signals.
- Interactive CPU scheduling, page replacement, deadlock avoidance, disk scheduling and file allocation labs.
- Controlled memory-growth workload for repeatable monitoring demonstrations.
- Read-only SHA-256 file integrity monitoring in a restricted sample folder.
- Aggregate network and disk I/O telemetry, diagnostics, CSV export and database backup.

## Important questions and answers
**Is this a real operating system?** No. It is a user-space OS management prototype and simulator, not a bootable OS or custom kernel.

**Is the anomaly detector AI?** No. It uses thresholds and robust rolling statistics (median/MAD). A trained ML predictor is future work.

**Does the CPU scheduler replace Windows/Linux scheduling?** No. It simulates textbook algorithms on supplied workloads and reports scheduling metrics.

**Does it kill suspicious processes?** No. It provides observations and recommendations. The only process it stops is its own capped lab workload.

**Does the file integrity monitor scan the whole computer?** No. It is restricted to the project's `watched/` folder and reads files only.

## Future work
A separately trained and evaluated forecasting model; Linux PSI and cgroups v2 integration; optional eBPF-based observability; authenticated multi-user access; richer audit logging; and carefully permissioned service recovery with explicit human approval.
