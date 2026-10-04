# Scale-Aware Region Identification System (SARIS) reveals region-of-interest selection variability in quantitative microscopy 

------

## Features

| Capability              | Details                                               |
| ----------------------- | ----------------------------------------------------- |
| **Graphical Interface** | Intuitive PyQt6 GUI, no coding required               |
| **Standalone Binary**   | Pre-built executable, no Python installation needed   |
| **Python CLI**          | Fully scriptable for batch pipelines and HPC clusters |
| **Selection Criteria**  | Signal Energy, Signal Entropy, Classic Contrast       |
| **Image Formats**       | TIFF, JPEG, PNG                                       |
| **Batch Processing**    | Process entire dataset folders in a single command    |
| **Export**              | CSV tables, individual ROI crops, summary PDF report  |
| **Cross-Platform**      | Windows, Linux, standalone executables available      |

------

## Requirements

| Dependency                    | Minimum Version                   |
| ----------------------------- | --------------------------------- |
| Python                        | 3.14+                             |
| [uv](https://astral.sh/uv)    | latest *(auto-installed by just)* |
| [just](https://just.systems/) | 1.14+                             |

> **Note:** `just` is a command-runner (like `make` but simpler). Install it with `cargo install just` or your system package manager. `uv` is the project's package manager and is installed automatically on first `just install` if not already present.
>
> If you are using the **standalone executable** (see [Standalone Executable](https://github.com/Tissue-Engineering-BioImaging-Lab/SARIS_-_Scale_Aware_Region_Identification_System/actions), no Python, `uv`, or `just` installation is required.

------

## Installation

### Option A : Standalone executable *(no Python required)*

Download the pre-built binary for your platform from the [Releases](https://github.com/Tissue-Engineering-BioImaging-Lab/auto_roi_analysis/releases) page and follow the [Standalone Executable](https://github.com/Tissue-Engineering-BioImaging-Lab/SARIS_-_Scale_Aware_Region_Identification_System/actions) guide below.

### Option B : Using `just` *(recommended)*

```bash
# 1. Clone the repository
git clone https://github.com/Tissue-Engineering-BioImaging-Lab/auto_roi_analysis.git
cd auto_roi_analysis

# 2. Install everything in one command
#    Ensures uv is present, syncs all dependencies via pyproject.toml or requirements.txt
just install

# 3. Run the GUI or any script via just (uv manages the environment automatically)
just start
```

### Option C : Manual installation

```bash
# 1. Clone the repository
git clone https://github.com/Tissue-Engineering-BioImaging-Lab/auto_roi_analysis.git
cd auto_roi_analysis

# 2. Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# 3. Sync dependencies
uv sync

# 4. Create required output directories
mkdir -p results/simulation var/log
```

### Verify installation

```bash
python -c "import lib; print('Auto-ROI ready ✅')"
```

------

## Quick Start

```bash
# GUI : point-and-click workflow
just start

# Batch simulation (window-size sweep)
just run cli.py
```

------

## GUI Application

Launch the interactive desktop application:

```bash
# Via just
just start

# Via uv directly
uv run gui.py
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

1. **Input folder** : point to the directory containing your images. All supported formats (TIFF, JPEG, PNG) are discovered automatically and scheduled for processing.
2. **Results folder** : choose where outputs for the session will be saved. The software creates the following structure inside it:

```
results/
├── roi_crops/           # Cropped ROI images for every processed file
└── results.csv          # ROI metadata including coordinates, criterion score, and rank per image
```

### Analysis Parameters

Once folders are chosen, the GUI prompts for the following parameters:

| Parameter          | Description                                                  | Example         |
| ------------------ | ------------------------------------------------------------ | --------------- |
| **Window Scale**   | ROI size as a fraction of image dimensions : `0.25` produces ROIs covering 25% of the width and height | `0.25`          |
| **Criterion**      | Metric used to score and rank candidate ROIs                 | `signal_energy` |
| **Rank**           | Which ranked ROI(s) to keep per image (e.g. top-1, top-3); controls how scores are filtered when writing crops/CSVs | `1`             |
| **Number of RoIs** | Total ROIs exported per image, combining the chosen rank and sampling strategy | `50`            |
| **Mode**           | `standard` for normal single-pass ROI selection; alternative modes affect logging verbosity and intermediate output | `standard`      |

### Notes

- The binary manages its own working directories and logs : no manual directory setup is needed.
- All behavior is otherwise identical to running `uv run gui.py` from a source installation.
- To build the binary yourself, see [Building from Source]).

------

## Python API

Auto-ROI exposes a composable Python API for integration into notebooks, scripts, and HPC pipelines. All public functions follow the project's pure-function / immutability contract : inputs are never mutated.

### Embedding SARIS as a module in another project

`cli.py`'s `main()` accepts an optional configuration dictionary instead of reading `sys.argv`, so SARIS can be vendored as a subrepository/submodule inside another codebase and driven entirely in-process — no subprocess call, no CLI flags, and no interference with the host program's own argument parsing. Any key left out of the dictionary falls back to a sensible default (see `cli.DEFAULT_ARGUMENTS`).

```python
import sys
sys.path.insert(0, "path/to/SARIS")  # only needed if SARIS isn't already importable

import cli

cli.main({
    "dataset_folders": ["/data/my_experiment/images"],
    "output_folder": "/data/my_experiment/roi_output",
    "criterias": ["classic-contrast", "signal-energy"],
    "window_scales": [0.1, 0.2],
    "number_samples": 5,
    "rank": "highest",
    "imaging_mode": "fluorescent",
    "saris_mode": "classic",       # or "ai-mode" for segmentation-guided ROI selection
    "jump_step": 0.02,
    "parallel": True,              # False runs single-process (easier to debug)
    "log_level": "INFO",
})
```

Every recognized key is documented in `cli.main`'s own docstring. The host application's `sys.argv` is never touched — `main()` only parses command-line flags when `cli.py` is run directly as a script (`python cli.py` / `just start-cli`).

------

## Command-Line Scripts

### `cli.py`

Sweeps window-size values across a dataset and records the chosen criteria score for each combination. Useful for calibrating the `window_scale` parameter.

```bash
# Via just (times the run automatically)
just run cli.py

# Via uv directly
uv run python cli.py
```

Results are written to `results/simulation/`.

### `analyze_criteria_v_window_size.py`

Reads the simulation output and produces publication-ready plots showing how each criterion behaves across window sizes.

```bash
just run analyze_criteria_v_window_size.py
# or
uv run python analyze_criteria_v_window_size.py
```

### Running in debug mode

```bash
just debug cli
```

### Profiling with Scalene

```bash
just profiler cli.py
```

------

## Project Structure

```
auto_roi_analysis/
│
├── lib/                              # Core library
├── gui.py                            # GUI entry point
├── cli.py                            # CLI entry point
├── results/simulation/               # Simulation outputs (git-ignored)
├── var/log/                          # Rotating log files (git-ignored)
├── pyproject.toml                    # Project metadata and dependencies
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

> PyInstaller packages all dependencies and hidden imports automatically. The `justfile` includes all required `--hidden-import` and `--collect-all` flags for `aicsimageio` and `PyQt5`.

------

## Docker

All deployments target Linux servers. Two images are provided for the
webfront/batch computation, plus a legacy standalone-binary image.

### Webfront + core-computation images

```bash
just docker-build-all       # builds saris-webapp and saris-core
# or individually:
just docker-build-webapp
just docker-build-core

just docker-run-webapp      # serves the Streamlit UI on :8501
just docker-run-core        # one-shot batch job over ./input -> ./output

just deploy                 # build both, bring the webfront up via compose
just undeploy                # stop and remove the compose-managed containers
```

| Image           | Dockerfile                     | Purpose                                    |
| --------------- | ------------------------------- | ------------------------------------------ |
| `saris-webapp`  | `dockerfile/Dockerfile.webapp`  | Streamlit browser UI (port 8501)           |
| `saris-core`    | `dockerfile/Dockerfile.core`    | Headless batch `auto_roi` over volumes     |

### Standalone-binary image (legacy)

```bash
just docker-image-linux
just docker-run-linux      # mounts $(pwd)/output → /build inside container
```

| Platform | File               |
| -------- | ------------------ |
| Linux    | `Dockerfile.linux` |

------

## Developer Workflow (`justfile` reference)

| Command                     | What it does                                       |
| --------------------------- | -------------------------------------------------- |
| `just install`              | Ensure uv is present, sync deps via pyproject.toml |
| `just start`                | Launch the GUI application                         |
| `just run <script.py>`      | Run any script with timing via uv                  |
| `just debug <module>`       | Run with `--log DEBUG`                             |
| `just profiler <script.py>` | Profile with Scalene                               |
| `just add <package>`        | `uv add <package>` and update lockfile             |
| `just remove <package>`     | `uv remove <package>` and update lockfile          |
| `just clean-data`           | Wipe `results/simulation/`                         |
| `just clean-log`            | Wipe `var/log/`                                    |
| `just backup-project`       | Zip entire project (excl. venv / .git)             |
| `just backup-results`       | Zip `results/simulation/`                          |
| `just build-bin`            | PyInstaller standalone binary                      |
| `just restart-project`      | Full clean + reinstall from scratch                |
| `just delete-project`       | Backup everything, then remove the venv            |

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

This project is licensed under the **GNU General Public License v3.0**. See the [LICENSE](https://github.com/Tissue-Engineering-BioImaging-Lab/SARIS_-_Scale_Aware_Region_Identification_System/blob/main/LICENSE) file for full terms.
