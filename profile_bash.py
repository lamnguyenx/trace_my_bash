import sys
import json
import subprocess
import re

# This script runs bash with a specific PS4 format to capture timing
# and converts it to the Chrome Trace Event Format.

def profile_bash(output_file="trace.json"):
    # PS4 format: +++<timestamp_in_seconds>+++
    # BASH_XTRACEFD=3 redirects the trace to file descriptor 3
    ps4 = '+++${EPOCHREALTIME}+++'
    cmd = ['bash', '--login', '-i', '-c', 'exit']
    
    print("Capturing bash startup...")
    
    # We use a subshell to redirect FD 3 to a pipe we can read
    process = subprocess.Popen(
        f"BASH_XTRACEFD=3 PS4='{ps4}' bash --login -i -x -c exit 3>&1 >/dev/null 2>&1",
        shell=True,
        stderr=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True
    )
    
    stdout, _ = process.communicate()

    lines = stdout.splitlines()
    print(f"Captured {len(lines)} lines of xtrace output")

    trace_events = []
    lines = stdout.splitlines()
    success_count = 0

    for i in range(len(lines) - 1):
        try:
            # Extract timestamps
            start_match = re.search(r'\+{2,}(.*?)\+{2,}', lines[i])
            end_match = re.search(r'\+{2,}(.*?)\+{2,}', lines[i+1])

            if start_match and end_match:
                success_count += 1
                start_ts = float(start_match.group(1)) * 1000000  # Convert to microseconds
                end_ts = float(end_match.group(1)) * 1000000

                # Clean the command name
                cmd_name = lines[i].split('+++')[-1].strip()

                trace_events.append({
                    "name": cmd_name[:50], # Truncate for readability
                    "cat": "bash_init",
                    "ph": "X", # Complete Event
                    "ts": start_ts,
                    "dur": end_ts - start_ts,
                    "pid": 1,
                    "tid": 1,
                    "args": {"full_cmd": cmd_name}
                })
            else:
                print(f"Skipped i={i}: start={bool(start_match)}, end={bool(end_match)}")
                if i < 5:
                    print(f"Line {i}: {lines[i][:100]}")
                    print(f"Line {i+1}: {lines[i+1][:100]}")
        except (ValueError, IndexError) as e:
            print(f"Exception at i={i}: {e}")
            continue

    print(f"Successful parses: {success_count}")

    with open(output_file, 'w') as f:
        json.dump({"traceEvents": trace_events}, f)
    
    print(f"Success! Trace saved to {output_file}")
    print("Open 'https://ui.perfetto.dev' and drag the file there to analyze.")

if __name__ == "__main__":
    profile_bash()