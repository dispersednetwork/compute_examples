#!/bin/bash
set -euo pipefail

echo "Running GPU benchmark …"
python3 /opt/gpu-workloads/benchmark.py
