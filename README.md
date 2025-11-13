# Auto-ROI: Automatic Region of Interest Analysis

Auto-ROI is a Python-based tool for automatically identifying and analyzing Regions of Interest (ROIs) in microscopy images. It provides a graphical user interface (GUI) for ease of use, as well as command-line scripts for batch processing and analysis.

## Features

-   **Graphical User Interface:** An intuitive GUI built with PyQt6 for selecting images, setting parameters, and running the analysis.
-   **Multiple Analysis Criteria:** Supports various criteria for identifying optimal ROIs, including signal energy, signal entropy, and classic contrast.
-   **Batch Processing:** Scripts for running analysis on entire datasets of images.
-   **Flexible Image Support:** Loads a variety of image formats, including TIFF, JPEG, PNG, and specialized microscopy formats like CZI and ND2.
-   **Export Results:** Saves analysis results in CSV format, and exports the identified ROIs as individual image files and a summary PDF report.
-   **Cross-Platform:** Can be run on Windows, macOS, and Linux. Standalone executables are built using GitHub Actions.

## Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/Tissue-Engineering-BioImaging-Lab/auto_roi_analysis.git
    cd auto_roi_analysis
    ```

2.  **Create a virtual environment:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install the dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

    Alternatively, you can use the `justfile` to install the project:
    ```bash
    just install
    ```

## Usage

### GUI Application

To run the GUI application, execute the following command:

```bash
python auto_roi_calculator.py
```

The GUI allows you to:
1.  Select an input folder containing your images.
2.  Select an output folder to save the results.
3.  Set the analysis parameters (criteria, window scale, number of samples, etc.).
4.  Start the analysis.

### Command-Line Scripts

The project includes scripts for more advanced analysis and batch processing.

-   `auto_roi_criteria_v_window_size.py`: Runs a simulation to analyze the effect of different window sizes on the selected criteria.
-   `analyze_criteria_v_window_size.py`: Analyzes the results of the simulation script and generates plots.

To run these scripts, you can use the following commands:

```bash
python auto_roi_criteria_v_window_size.py
python analyze_criteria_v_window_size.py
```

## Project Structure

```
.
├── lib/                # Core library code
│   ├── auto_roi/       # ROI calculation and analysis logic
│   ├── gui/            # GUI components
│   ├── image_process/  # Image loading and processing
│   ├── log/            # Logging configuration
│   ├── misc/           # Miscellaneous utilities
│   └── stats/          # Statistical analysis and plotting
├── auto_roi_calculator.py # Main GUI application
├── analyze_criteria_v_window_size.py # Analysis script
├── auto_roi_criteria_v_window_size.py # Simulation script
├── requirements.txt    # Python dependencies
├── justfile            # Command shortcuts
└── ...
```

## Building from Source

You can build a standalone executable from the source code using PyInstaller. The `justfile` provides a convenient command for this:

```bash
just build
```

This will create a single executable file in the `dist/` directory.

### Docker

The project also includes Dockerfiles for building the application in a containerized environment. This is particularly useful for creating Linux builds.

-   `dockerfile_for_build/dockerfile_build.txt`: Dockerfile for building the Linux executable.
-   `dockerfile_for_build/windows_dockerfile.txt`: Dockerfile for building the Windows executable.

Refer to the files in the `dockerfile_for_build` directory for more details on how to use them.

## Contributing

Contributions are welcome! Please follow these steps:

1.  Fork the repository.
2.  Create a new branch for your feature or bug fix.
3.  Make your changes, adhering to the project's coding style.
4.  Submit a pull request, referencing any relevant issues.

Please use the provided issue and pull request templates.

## License

This project is licensed under the GNU General Public License v3.0. See the [LICENSE](LICENSE) file for details.