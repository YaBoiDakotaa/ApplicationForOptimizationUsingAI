# PC Optimizer (Local CLI App)

A lightweight Python application you can run on your own machine to help optimize your PC safely.

## Features

- **Cleanup** temporary/cache folders (`cleanup`)
- **System report** for disk + optional memory/process usage (`report`)
- **Optimization tips** checklist (`tips`)

## Requirements

- Python 3.10+
- Optional: `psutil` for richer process/memory reporting

```bash
pip install psutil
```

## Usage

```bash
python3 pc_optimizer.py cleanup --dry-run
python3 pc_optimizer.py cleanup
python3 pc_optimizer.py report
python3 pc_optimizer.py tips
```

## Notes

- The cleanup routine targets common temporary/cache paths only.
- Use `--dry-run` first to preview potential reclaimed space.
- Run with the same user account you want to optimize.
