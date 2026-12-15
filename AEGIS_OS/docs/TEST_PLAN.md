# AEGIS OS 3.0 Test Plan

Run `python -m unittest discover -s tests -v`.

Coverage includes:
- Memory and CPU threshold incidents and normal-load behavior.
- Adaptive anomaly spike detection.
- SQLite metric and incident round-trip persistence.
- FCFS and Round Robin scheduling metrics.
- LRU page replacement fault counts and invalid frame input.
- Banker's safe sequence.
- SSTF disk head movement.
- Contiguous file block allocation.

Manual integration checks:
1. Start with `python run.py`; confirm `/api/health` and `/api/docs` load.
2. Confirm Overview, Processes, Incidents, Recovery Lab and Diagnostics work.
3. Run each OS Algorithm Lab using its default sample.
4. Verify Network & I/O cards show host counters.
5. Put a sample text file in `watched/`, create a baseline, edit it, then verify and confirm it appears as changed.
6. Download SQLite backup and CSV report.
7. Stop the application and restart; confirm recent metrics/incidents remain in SQLite.
