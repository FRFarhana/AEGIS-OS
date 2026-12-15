"""Bounded, harmless memory-growth workload for classroom demonstrations."""
import sys, time
cap_mb = max(16, min(int(sys.argv[1]) if len(sys.argv) > 1 else 128, 256))
chunks = []
for _ in range(cap_mb):
    chunks.append(bytearray(1024 * 1024))
    time.sleep(0.08)
while True:
    time.sleep(1)
