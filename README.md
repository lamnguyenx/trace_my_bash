# Bash Startup Profiling Tools

These tools help profile and generate Chrome-trace-compatible traces for bash shell startup performance, allowing you to pinpoint what's causing slowness (e.g., slow sourcing of ~/.bashrc, expensive commands, or external tool calls).

## Scripts Overview

### 1. `profile_bash.py` (Python Script)
Generates a detailed Chrome-trace JSON file from bash startup, compatible with `chrome://tracing` or [ui.perfetto.dev](https://ui.perfetto.dev).

- **What it does**: Runs a traced bash session, captures timestamps for each command via xtrace, and converts to JSON events.
- **Output**: `trace.json` with timeline of commands and durations.
- **Requirements**: Python 3, bash with `EPOCHREALTIME` support (bash 5.0+).

### 2. `quick_profile.sh` (Bash Script)
Quick manual profiling without JSON generation.

- **What it does**: Prints timestamps for each command during startup to stdout.
- **Output**: Console output with timestamps; manually scan for slow spots.
- **Requirements**: Bash with `date` command.

### 3. `analyze_bash_x_trace_json.py` (Python Script)
Analyzes the generated `trace.json` to show top slowest events.

- **What it does**: Loads `trace.json`, sorts events by duration, and prints summary with top 10 bottlenecks.
- **Output**: Console summary of total time and slowest commands.
- **Requirements**: Python 3, generated `trace.json`.

## Usage

### Using `profile_bash.py`
1. Make the script executable (optional): `chmod +x profile_bash.py`
2. Run it: `python3 profile_bash.py`
3. It will output `trace.json` in the current directory.
4. Visualize:
   - Open [ui.perfetto.dev](https://ui.perfetto.dev) in a browser.
   - Drag and drop `trace.json` onto the page.
   - Alternatively, open Chrome and go to `chrome://tracing`, then load the file.

### Using `quick_profile.sh`
1. Make executable: `chmod +x quick_profile.sh`
2. Run: `./quick_profile.sh`
3. Review the console output for timestamps. Look for large gaps (e.g., from `0.123` to `2.456` indicates ~2 seconds delay).

### Using `analyze_bash_x_trace_json.py`
1. Run after generating `trace.json`: `python3 analyze_bash_x_trace_json.py`
2. Optional: Specify custom trace file: `python3 analyze_bash_x_trace_json.py path/to/trace.json`
3. Review the output for total startup time and top slowest events.

## What to Look For
- **Long Bars/Events**: In the trace timeline, wider bars indicate slower commands. Common culprits:
  - Sourcing large files (e.g., `source ~/.bashrc`).
  - External binaries like `nvm use`, `git branch`, or `brew` checks.
  - Loops calling expensive operations (e.g., `ls` in a prompt setup).
- **Repetitive Patterns**: Many small bars might indicate inefficient loops.
- **Gaps**: In the quick script, large jumps in timestamps between lines.

## Tips
- Run multiple times and compare traces, as startup can vary.
- If your bash version lacks `EPOCHREALTIME`, modify `PS4` in the scripts to use `$(date +%s%N)`.
- For non-interactive sessions, edit the bash flags (e.g., remove `-i`).
- If traces are too noisy, add filtering in `profile_bash.py` (e.g., skip builtins).

## Troubleshooting
- **No output in trace.json**: Ensure bash startup sources your config files. Check with `bash -i -c 'echo test'`.
- **Permission errors**: Run as your user; no sudo needed.
- **Invalid JSON**: If Chrome/Perfetto rejects the file, verify the JSON structure (should start with `{"traceEvents": [...]}`).

For issues or improvements, check the code comments or modify as needed.