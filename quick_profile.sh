#!/bin/bash
# Quick bash startup profiling script
# Run this to see timestamps for each command during bash startup
# Usage: ./quick_profile.sh

echo "Starting quick bash startup profile..."
echo "Timestamps are in seconds.nanoseconds format."
echo "Look for large jumps in the timestamp to identify slow commands."
echo ""

PS4='+ $(date "+%s.%N") ' bash -i -x -c exit

echo ""
echo "Profile complete. Manually review the output above for bottlenecks."