# Scale-Aware Region Identification System (SARIS): Automatic Region of Interest Selection

------

## Table of Contents

1. [Features](https://claude.ai/chat/0ccdb863-39de-4db4-958f-e67a1bef73c3#-features)
2. [Requirements](https://claude.ai/chat/0ccdb863-39de-4db4-958f-e67a1bef73c3#-requirements)
3. [Installation](https://claude.ai/chat/0ccdb863-39de-4db4-958f-e67a1bef73c3#-installation)
4. [Quick Start](https://claude.ai/chat/0ccdb863-39de-4db4-958f-e67a1bef73c3#-quick-start)
5. [GUI Application](https://claude.ai/chat/0ccdb863-39de-4db4-958f-e67a1bef73c3#-gui-application)
6. [Standalone Executable](https://claude.ai/chat/0ccdb863-39de-4db4-958f-e67a1bef73c3#-standalone-executable)
7. [Python API](https://claude.ai/chat/0ccdb863-39de-4db4-958f-e67a1bef73c3#-python-api)
8. [Command-Line Scripts](https://claude.ai/chat/0ccdb863-39de-4db4-958f-e67a1bef73c3#-command-line-scripts)
9. [Project Structure](https://claude.ai/chat/0ccdb863-39de-4db4-958f-e67a1bef73c3#-project-structure)
10. [Building from Source](https://claude.ai/chat/0ccdb863-39de-4db4-958f-e67a1bef73c3#-building-from-source)
11. [Docker](https://claude.ai/chat/0ccdb863-39de-4db4-958f-e67a1bef73c3#-docker)
12. [Contributing](https://claude.ai/chat/0ccdb863-39de-4db4-958f-e67a1bef73c3#-contributing)
13. [License](https://claude.ai/chat/0ccdb863-39de-4db4-958f-e67a1bef73c3#-license)

------

## Features

| Capability              | Details                                               |
| ----------------------- | ----------------------------------------------------- |
| **Graphical Interface** | Intuitive PyQt6 GUI, no coding required               |
| **Standalone Binary**   | Pre-built executable — no Python installation needed  |
| **Python API**          | Fully scriptable for batch pipelines and HPC clusters |
| **Selection Criteria**  | Signal Energy, Signal Entropy, Classic Contrast       |
| **Image Formats**       | TIFF, JPEG, PNG                                       |
| **Batch Processing**    | Process entire dataset folders in a single command    |
| **Export**              | CSV tables, individual ROI crops, summary PDF report  |
| **Cross-Platform**      | Windows, Linux, standalone executables available      |

------

## Requirements

| Dependency                    | Minimum Version                 |
| ----------------------------- | ------------------------------- |
| Python                        | 3.12+                           |
| pip                           | 23+                             |
| [just](https://just.systems/) | 1.14+ *(optional, recommended)* |

> **Note:** `just` is a command-runner (like `make` but simpler). It is **optional** — every `just <recipe>` has a plain shell equivalent shown below. Install it with `cargo install just` or your system package manager.
>
> If you are using the **standalone executable** (see [Standalone Executable](https://claude.ai/chat/0ccdb863-39de-4db4-958f-e67a1bef73c3#-standalone-executable)), no Python, pip, or `just` installation is required.

------

## Installation

### Option A — Using `just` *(recommended)*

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

### Option B — Manual installation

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

### Option C — Standalone executable *(no Python required)*

Download the pre-built binary for your platform from the [Releases](https://github.com/Tissue-Engineering-BioImaging-Lab/auto_roi_analysis/releases) page and follow the [Standalone Executable](https://claude.ai/chat/0ccdb863-39de-4db4-958f-e67a1bef73c3#-standalone-executable) guide below.

### Verify installation

```bash
python -c "import lib; print('Auto-ROI ready ✅')"
```

------

## Quick Start

```bash
# GUI — point-and-click workflow
just start
# or: python auto_roi_calculator.py

# Batch simulation (window-size sweep)
just run api.py
```

------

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

------

## Standalone Executable

The standalone binary (`auto_roi_calculator` on Linux/macOS, `auto_roi_calculator.exe` on Windows) provides the full GUI experience without requiring a Python installation. Download it from the [Releases](https://github.com/Tissue-Engineering-BioImaging-Lab/auto_roi_analysis/releases) page and run it directly.

### First Launch

On first launch the executable automatically creates a `var/log/` directory next to the binary (or inside the project tree if unpacked from a release archive). Rotating log files are written there for every run, which is useful for diagnosing issues or reviewing past sessions.

### Guided Folder Selection

The software walks you through folder selection before any analysis begins:

1. **Input folder** — point to the directory containing your images. All supported formats (TIFF, JPEG, PNG) are discovered automatically and scheduled for processing.
2. **Results folder** — choose where outputs for the session will be saved. The software creates the following structure inside it:

```
results/
├── roi_crops/           # Cropped ROI images for every processed file
└── results.csv          # (or a folder of CSVs) — ROI metadata including
                         #   coordinates, criterion score, and rank per image
```

### Analysis Parameters

Once folders are chosen, the GUI prompts for the following parameters:

| Parameter          | Description                                                  | Example         |
| ------------------ | ------------------------------------------------------------ | --------------- |
| **Window Scale**   | ROI size as a fraction of image dimensions — `0.25` produces ROIs covering 25 % of the width and height | `0.25`          |
| **Criterion**      | Metric used to score and rank candidate ROIs                 | `signal_energy` |
| **Rank**           | Which ranked ROI(s) to keep per image (e.g. top-1, top-3); controls how scores are filtered when writing crops/CSVs | `1`             |
| **Number of RoIs** | Total ROIs exported per image, combining the chosen rank and sampling strategy | `50`            |
| **Mode**           | `standard` for normal single-pass ROI selection; alternative modes affect logging verbosity and intermediate output | `standard`      |

### Notes

- The binary manages its own working directories and logs — no manual directory setup is needed.
- All behavior is otherwise identical to running `python auto_roi_calculator.py` from a source installation.
- To build the binary yourself, see [Building from Source](https://claude.ai/chat/0ccdb863-39de-4db4-958f-e67a1bef73c3#-building-from-source).

------

## Python API

Auto-ROI exposes a composable Python API for integration into notebooks, scripts, and HPC pipelines. All public functions follow the project's pure-function / immutability contract — inputs are never mutated.

------

## Command-Line Scripts

### `api.py`

Sweeps window-size values across a dataset and records the chosen criteria score for each combination. Useful for calibrating the `window_scale` parameter.

```bash
# Via just (times the run automatically)
just run api.py

# Via Python directly
python api.py
```

Results are written to `results/simulation/`.

### `analyze_criteria_v_window_size.py`

Reads the simulation output and produces publication-ready plots showing how each criterion behaves across window sizes.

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

------

## Project Structure

```
auto_roi_analysis/
│
├── lib/                              # Core library
├── gui.py                            # GUI entry point
├── api.py                            # CLI entry point
├── results/simulation/               # Simulation outputs (git-ignored)
├── var/log/                          # Rotating log files (git-ignored)
├── requirements.txt                  # Pinned Python dependencies
├── justfile                          # Developer command shortcuts
└── README.md
```

------

## Building from Source

Build a self-contained executable (no Python required on target machine):

```bash
# Via just
just build-bin

# Output
dist/
└── auto_roi_calculator      # Linux / macOS
    auto_roi_calculator.exe  # Windows
```

> PyInstaller packages the venv and all hidden imports automatically. The `justfile` includes all required `--hidden-import` and `--collect-all` flags for `aicsimageio` and `PyQt6`.

------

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

------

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

------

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

------

## License

This project is licensed under the **GNU General Public License v3.0**.
 See the [LICENSE](https://claude.ai/chat/LICENSE) file for full terms.