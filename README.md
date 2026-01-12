# Bash Startup Profiling Tool

This tool helps profile and generate Chrome-trace-compatible traces for bash shell startup performance, allowing you to pinpoint what's causing slowness (e.g., slow sourcing of ~/.bashrc, expensive commands, or external tool calls).

## Script Overview

### `trace_my_bash.py` (Python Script)
Generates a detailed Chrome-trace JSON file from bash startup, analyzes it for bottlenecks, and saves both the trace and analysis to timestamped files, compatible with `chrome://tracing` or [ui.perfetto.dev](https://ui.perfetto.dev).

- **What it does**: Runs a traced bash session, captures timestamps for each command via xtrace, converts to JSON events, analyzes the top slowest events, and saves everything.
- **Output**:
  - `exp/traces/<timestamp>-trace.json` with timeline of commands and durations.
  - `exp/traces/<timestamp>-trace-analysis.md` with summary of total time and top 10 slowest events.
  - Console output of the analysis.
- **Requirements**: Python 3, bash with `EPOCHREALTIME` support (bash 5.0+).

## Usage

### Using `trace_my_bash.py`
1. Make the script executable (optional): `chmod +x trace_my_bash.py`
2. Run it: `./trace_my_bash.py` or `python3 trace_my_bash.py`
3. It will create the `exp/traces/` directory if it doesn't exist and output timestamped files there.
4. Visualize the trace:
   - Open [ui.perfetto.dev](https://ui.perfetto.dev) in a browser.
   - Drag and drop the `<timestamp>-trace.json` file onto the page.
   - Alternatively, open Chrome and go to `chrome://tracing`, then load the file.
5. Review the analysis in the console or the `.md` file for total startup time and top bottlenecks.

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