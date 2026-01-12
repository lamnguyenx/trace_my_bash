#!/usr/bin/env python3
import sys
import json
import subprocess
import re
import os
import datetime
import typing as tp

# This script runs bash with a specific PS4 format to capture timing
# and converts it to the Chrome Trace Event Format, then analyzes it.


def profile_bash(output_file: str = "trace.json") -> None:
    # PS4 format: +++<timestamp_in_seconds>+++
    # BASH_XTRACEFD=3 redirects the trace to file descriptor 3
    ps4 = "+++${EPOCHREALTIME}+++"
    cmd = ["bash", "--login", "-i", "-c", "exit"]

    print("Capturing bash startup...")

    # We use a subshell to redirect FD 3 to a pipe we can read
    process = subprocess.Popen(
        f"BASH_XTRACEFD=3 PS4='{ps4}' bash --login -i -x -c exit 3>&1 >/dev/null 2>&1",
        shell=True,
        stderr=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    )

    stdout, _ = process.communicate()

    lines = stdout.splitlines()
    print(f"Captured {len(lines)} lines of xtrace output")

    trace_events = []
    success_count = 0

    for i in range(len(lines) - 1):
        try:
            # Extract timestamps
            start_match = re.search(pattern=r"\+{2,}(.*?)\+{2,}", string=lines[i])
            end_match = re.search(pattern=r"\+{2,}(.*?)\+{2,}", string=lines[i + 1])

            if start_match and end_match:
                success_count += 1
                start_ts = (
                    float(start_match.group(1)) * 1000000
                )  # Convert to microseconds
                end_ts = float(end_match.group(1)) * 1000000

                # Clean the command name
                cmd_name = lines[i].split("+++")[-1].strip()

                trace_events.append(
                    {
                        "name": cmd_name[:50],  # Truncate for readability
                        "cat": "bash_init",
                        "ph": "X",  # Complete Event
                        "ts": start_ts,
                        "dur": end_ts - start_ts,
                        "pid": 1,
                        "tid": 1,
                        "args": {"full_cmd": cmd_name},
                    }
                )
            else:
                print(
                    f"Skipped i={i}: start={bool(start_match)}, end={bool(end_match)}"
                )
                if i < 5:
                    print(f"Line {i}: {lines[i][:100]}")
                    print(f"Line {i+1}: {lines[i+1][:100]}")
        except (ValueError, IndexError) as e:
            print(f"Exception at i={i}: {e}")
            continue

    print(f"Successful parses: {success_count}")

    with open(file=output_file, mode="w") as f:
        json.dump(obj={"traceEvents": trace_events}, fp=f)

    print(f"Success! Trace saved to {output_file}")
    print("Open 'https://ui.perfetto.dev' and drag the file there to analyze.")


def analyze_trace(trace_file: str = "trace.json") -> str:
    try:
        with open(file=trace_file) as f:
            data = json.load(fp=f)
    except FileNotFoundError:
        return f"Error: {trace_file} not found."
    except json.JSONDecodeError:
        return f"Error: {trace_file} is not valid JSON."

    events = data.get("traceEvents", [])
    if not events:
        return "No events found in trace."

    # Sort by duration descending
    sorted_events = sorted(events, key=lambda x: x["dur"], reverse=True)

    total_time = sum(e["dur"] for e in events) / 1000000  # to seconds

    output = []
    output.append("Bash Startup Trace Analysis")
    output.append(f"Total events: {len(events)}")
    output.append(f"Total startup time: {total_time:.2f} seconds")
    output.append("\nTop 10 slowest events:")
    output.append("-" * 50)

    for i, e in enumerate(sorted_events[:10], 1):
        dur_ms = e["dur"] / 1000
        name = e["name"][:60]  # Truncate long names
        output.append(f"{i}. {name} - {dur_ms:.2f} ms")

    return "\n".join(output)


if __name__ == "__main__":
    timeslug = datetime.datetime.now().strftime(format="%Y%m%d_%H%M%S")
    os.makedirs("exp/traces", exist_ok=True)
    output_file = f"exp/traces/{timeslug}-trace.json"
    profile_bash(output_file)
    analysis = analyze_trace(output_file)
    print(analysis)
    with open(file=f"exp/traces/{timeslug}-trace-analysis.md", mode="w") as f:
        f.write(analysis)
