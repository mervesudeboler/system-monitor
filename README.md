# System Monitor

Real-time terminal system monitor — CPU, RAM, Disk, Network & Processes.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=flat-square&logo=python)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)
![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20macOS-lightgrey?style=flat-square)

## Features
- CPU usage (total + per-core) with frequency
- RAM & Swap with usage bars
- Disk partitions with I/O counters
- Network interfaces (sent/received bytes)
- Top N processes sorted by CPU
- Live auto-refresh with `--watch`
- JSON snapshot export

## Installation
```bash
git clone https://github.com/mervesudeboler/system-monitor.git
cd system-monitor
pip3 install -r requirements.txt
```

## Usage
```bash
python3 monitor.py              # single snapshot
python3 monitor.py --watch 2    # refresh every 2s
python3 monitor.py --top 20     # show top 20 processes
python3 monitor.py --output snap.json  # save to JSON
```

## License
MIT License — Merve Sude Böler
