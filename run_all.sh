#!/usr/bin/env bash
# Run everything: the test suite, the Figure 1 reproduction, the experiment.
set -euo pipefail
cd "$(dirname "$0")"
python3 -m unittest discover -s tests -t . -v
python3 scripts/run_figure1.py
python3 scripts/run_experiment.py
echo "all outputs are in results/"
