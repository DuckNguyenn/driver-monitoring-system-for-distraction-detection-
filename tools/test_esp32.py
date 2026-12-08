"""Bench verification of ESP32 ACK latency. Does not flash the device."""
import argparse
from pathlib import Path
import sys
import time
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from driver_monitor.alerting import SerialLink

parser = argparse.ArgumentParser()
parser.add_argument("--port", required=True)
parser.add_argument("--hold-seconds", type=float, default=0.5,
                    help="Keep the buzzer command active for this many seconds (default: 0.5).")
args = parser.parse_args()
if not 0 < args.hold_seconds <= 60:
    parser.error("--hold-seconds must be greater than 0 and at most 60")
link = SerialLink(args.port)
try:
    link.send(False)
    start = time.monotonic()
    link.send(True, ("bench_test",))
    print(f"ALERT 1 ACK latency: {(time.monotonic()-start)*1000:.1f} ms")
    print(f"ON for {args.hold_seconds:g} s: listen or measure across the buzzer.", flush=True)
    deadline = time.monotonic() + args.hold_seconds
    while (remaining := deadline - time.monotonic()) > 0:
        time.sleep(min(0.5, remaining))
        if time.monotonic() < deadline:
            link.send(True, ("bench_test",))
    link.send(False)
    print("ACK test passed. Physical buzzer and unplug/2s timeout still require observation.")
finally:
    try: link.send(False)
    finally: link.close()
