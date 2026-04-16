# Scale-Aware Region Identification System (SARIS): Automatic Region of Interest Selection

---

##  Table of Contents

1. [Features](#-features)
2. [Requirements](#-requirements)
3. [Installation](#-installation)
4. [Quick Start](#-quick-start)
5. [GUI Application](#-gui-application)
6. [Python API](#-python-api)
7. [Command-Line Scripts](#-command-line-scripts)
8. [Project Structure](#-project-structure)
9. [Building from Source](#-building-from-source)
10. [Docker](#-docker)
11. [Contributing](#-contributing)
12. [License](#-license)

---

## Features

| Capability              | Details                                               |
| ----------------------- | ----------------------------------------------------- |
| **Graphical Interface** | Intuitive PyQt6 GUI,  no coding required              |
| **Python API**          | Fully scriptable for batch pipelines and HPC clusters |
| **Selection Criteria**  | Signal Energy, Signal Entropy, Classic Contrast       |
| **Image Formats**       | TIFF, JPEG, PNG                                       |
| **Batch Processing**    | Process entire dataset folders in a single command    |
| **Export**              | CSV tables, individual ROI crops, summary PDF report  |
| **Cross-Platform**      | Windows, Linux,  standalone executables available     |

---

## Requirements

| Dependency                    | Minimum Version                 |
| ----------------------------- | ------------------------------- |
| Python                        | 3.12+                           |
| pip                           | 23+                             |
| [just](https://just.systems/) | 1.14+ *(optional, recommended)* |

> **Note:** `just` is a command-runner (like `make` but simpler). It is
> **optional**,  every `just <recipe>` has a plain shell equivalent shown
> below. Install it with `cargo install just` or your system package manager.

---

## Installation

### Option A,  Using `just` *(recommended)*

```bash
# 1. Clone the repository
git clone https://github.com/Tissue-Engineering-BioImaging-Lab/auto_roi_analysis.git
cd auto_roi_analysis

# 2. Install everything in one command
#    Creates venv/, installs all pip dependencies,
#    and creates results/ and var/log/ directories automatically.
just install

# 3. Activate the virtual environment
source venv/bin/activate
```

### Option B,  Manual installation

```bash
# 1. Clone the repository
git clone https://github.com/Tissue-Engineering-BioImaging-Lab/auto_roi_analysis.git
cd auto_roi_analysis

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate          # macOS / Linux
# venv\Scripts\activate.bat       # Windows

# 3. Upgrade pip and install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 4. Create required directories
mkdir -p results/simulation var/log
```

### Verify installation

```bash
python -c "import lib; print('Auto-ROI ready ✅')"
```

---

## Quick Start

```bash
# GUI,  point-and-click workflow
just start
# or: python auto_roi_calculator.py

# Batch simulation (window-size sweep)
just run api.py
```

---

## GUI Application

Launch the interactive desktop application:

```bash
# Via just
just start

# Via Python directly (venv must be active)
python auto_roi_calculator.py
```

### Workflow

```
┌─────────────────────────────────────────────────────────────┐
│  1. Select Input Folder   →  folder containing your images  │
│  2. Select Output Folder  →  where results will be saved    │
│  3. Set Parameters        →  see table below                │
│  4. Click "Start"         →  analysis runs in background    │
│  5. Inspect Results       →  CSV + PDF open automatically   │
└─────────────────────────────────────────────────────────────┘
```

### Parameter Reference

| Parameter             | Description                               | Recommended Default |
| --------------------- | ----------------------------------------- | ------------------- |
| **Criteria**          | Metric used to rank ROI quality           | `signal_energy`     |
| **Window Scale**      | ROI size as a fraction of image dimension | `0.25`              |
| **Number of Samples** | Candidate ROIs evaluated per image        | `50`                |
| **Output Format**     | File type for exported ROI crops          | `tiff`              |

### Outputs

After a successful run the output folder contains:

```
output/
├── results.csv          # Per-image scores and coordinates
├── roi_crops/           # Individual cropped ROI images
│   ├── image_001_roi.tiff
│   └── ...
└── report.pdf           # Summary PDF with top-ranked ROIs
```

---

## Python API

Auto-ROI exposes a composable Python API for integration into notebooks,
scripts, and HPC pipelines. All public functions follow the project's
pure-function / immutability contract,  inputs are never mutated.

---

## Command-Line Scripts

### `api.py`

Sweeps window-size values across a dataset and records the chosen criteria
score for each combination. Useful for calibrating the `window_scale`
parameter.

```bash
# Via just (times the run automatically)
just run api.py

# Via Python directly
python api.py
```

Results are written to `results/simulation/`.

### `analyze_criteria_v_window_size.py`

Reads the simulation output and produces publication-ready plots showing how
each criterion behaves across window sizes.

```bash
just run analyze_criteria_v_window_size.py
# or
python analyze_criteria_v_window_size.py
```

### Running in debug mode

```bash
just debug api
```

### Profiling with Scalene

```bash
just profiler api.py
```

---

## Project Structure

```
auto_roi_analysis/
│
├── lib/                              # Core library
├── gui.py           									# GUI entry point
├── api.py														# CLI entry point
├── results/simulation/               # Simulation outputs (git-ignored)
├── var/log/                          # Rotating log files (git-ignored)
├── requirements.txt                  # Pinned Python dependencies
├── justfile                          # Developer command shortcuts
└── README.md
```

---

## Building from Source

Build a self-contained executable (no Python required on target machine):

```bash
# Via just
just build-bin

# Output
dist/
└── auto_roi_calculator   # Linux / macOS
    auto_roi_calculator.exe  # Windows
```

> PyInstaller packages the venv and all hidden imports automatically.
> The `justfile` includes all required `--hidden-import` and
> `--collect-all` flags for `aicsimageio` and `PyQt6`.

---

## Docker

Docker images are provided for reproducible cross-platform builds.

### Build all platform images

```bash
just docker-image          # builds linux + mac + windows in parallel
# or individually:
just docker-image-linux
# just docker-image-mac   # not for mac-os
just docker-image-windows
```

### Run a container

```bash
just docker-run-linux      # mounts $(pwd)/output → /build inside container
```

### Dockerfile locations

| Platform | File                 |
| -------- | -------------------- |
| Linux    | `Dockerfile.linux`   |
| macOS    | `Dockerfile.mac`     |
| Windows  | `Dockerfile.windows` |

---

## Developer Workflow (`justfile` reference)

| Command                     | What it does                                  |
| --------------------------- | --------------------------------------------- |
| `just install`              | Create venv, install deps, create output dirs |
| `just start`                | Launch the GUI application                    |
| `just run <script.py>`      | Run any script with timing                    |
| `just debug <module>`       | Run with `--log DEBUG`                        |
| `just profiler <script.py>` | Profile with Scalene                          |
| `just add <package>`        | `pip install` + freeze `requirements.txt`     |
| `just remove <package>`     | `pip uninstall` + freeze `requirements.txt`   |
| `just update-requirements`  | Regenerate `requirements.txt` from venv       |
| `just clean-data`           | Wipe `results/simulation/`                    |
| `just clean-log`            | Wipe `var/log/`                               |
| `just backup-project`       | Zip entire project (excl. venv/.git)          |
| `just backup-results`       | Zip `results/simulation/`                     |
| `just build-bin`            | PyInstaller standalone binary                 |
| `just restart-project`      | Full clean + reinstall from scratch           |

---

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository.
2. Create a feature branch: `git checkout -b feat/your-feature`
3. Implement changes following the project's coding standards (see `CONTRIBUTING.md`).
4. Add or update tests: `pytest --cov=lib`
5. Submit a pull request referencing any relevant issues.

**Commit convention:**

```
feat(criteria): add Haralick texture energy scorer

- Implement GLCM-based energy metric in lib/auto_roi/criteria.py
- Add parametrized pytest suite (18/18 passed, 94% coverage)
- Docstrings with numerical examples
```

---

## License

This project is licensed under the **GNU General Public License v3.0**.  
See the [LICENSE](LICENSE) file for full terms.