#!/usr/bin/env python3
"""
Analyze bash xtrace JSON trace file and show top slowest events.

Usage: python3 analyze_bash_x_trace_json.py [trace.json]
"""

import json
import sys

def analyze_trace(trace_file="trace.json"):
    try:
        with open(trace_file) as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"Error: {trace_file} not found.")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"Error: {trace_file} is not valid JSON.")
        sys.exit(1)

    events = data.get("traceEvents", [])
    if not events:
        print("No events found in trace.")
        return

    # Sort by duration descending
    sorted_events = sorted(events, key=lambda x: x['dur'], reverse=True)

    total_time = sum(e['dur'] for e in events) / 1000000  # to seconds

    print(f"Bash Startup Trace Analysis")
    print(f"Total events: {len(events)}")
    print(f"Total startup time: {total_time:.2f} seconds")
    print("\nTop 10 slowest events:")
    print("-" * 50)

    for i, e in enumerate(sorted_events[:10], 1):
        dur_ms = e['dur'] / 1000
        name = e['name'][:60]  # Truncate long names
        print(f"{i}. {name} - {dur_ms:.2f} ms")

if __name__ == "__main__":
    trace_file = sys.argv[1] if len(sys.argv) > 1 else "trace.json"
    analyze_trace(trace_file)