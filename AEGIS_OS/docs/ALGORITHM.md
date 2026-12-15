# AEGIS OS 3.0 — Algorithm Notes

## Adaptive anomaly detection
A rolling window stores up to 20 CPU and memory samples. After warm-up, the detector calculates median and median absolute deviation (MAD). A high positive deviation relative to robust spread creates an investigation signal. Explicit thresholds also flag high CPU and memory. This is statistical detection, not trained ML.

## CPU scheduling
- FCFS: choose the earliest-arrived ready process.
- SJF: choose the ready process with the smallest total burst (non-preemptive).
- SRTF: preempt when a process arrives with a shorter remaining burst.
- Priority: choose the ready process with the lowest numeric priority (non-preemptive).
- Round Robin: cycle through the ready queue with a configurable quantum.
Metrics include completion time, turnaround, waiting and response time.

## Page replacement
- FIFO evicts the page loaded earliest.
- LRU evicts the page with the oldest last-reference index.
- Optimal evicts the page whose next use is farthest in the future (or never occurs).
The simulator reports hits, faults and fault percentage.

## Banker's safety test
Compute `Need = Maximum - Allocation`. Repeatedly find an unfinished process whose need is no greater than the current work vector; mark it complete and release its allocation into work. If all processes can finish, the state is safe and the completion order is a safe sequence.

## Disk scheduling
- FCFS follows request arrival order.
- SSTF selects the closest pending cylinder.
- SCAN and C-SCAN travel to disk boundaries; LOOK and C-LOOK reverse or wrap at the last request instead.
The reported movement is the sum of absolute differences between consecutive head positions.

## File allocation
- Contiguous assigns a consecutive run of blocks.
- Linked assigns a block chain and reports next-block pointers.
- Indexed assigns a logical index block and lists data blocks.
Reserved blocks can be supplied to demonstrate fragmentation. This is a block-allocation model only; it does not create files on the host disk.

## Process risk and health scores
Both are transparent heuristics for display and triage, not diagnoses or security verdicts.
