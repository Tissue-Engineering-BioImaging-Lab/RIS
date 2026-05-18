# Justfile

# Variables
today := `date +'%e-%b-%y_%H-%M-%S'`
version := "0.0.1"

venv_dir := ".venv"
pypy_venv_dir := ".pypy-venv"

requirements := "requirements.txt"
results_dir := "results/simulation/"
backup_results_dir := "var/backup/results"
varlog := "var/log/"
backup_project_dir := "var/backup/project"

main_file_1 := "auto_roi_criteria_v_dataset.py"
main_file_2 := "auto_roi_criteria_v_window_size.py"
main_gui_app := "gui.py"
main_bin := "bin"

icon := "art/icon/teb_icon.ico"

dockerfile-linux := "Dockerfile.linux"
dockerfile-maxosx := "Dockerfile.macosx"
dockerfile-windows := "Dockerfile.windows"

platform-linux := "linux/amd64"
platform-macosx := "darwin/amd64"
platform-windows := "windows/amd64"

# Show all the setup scripts in justfile
just:
  @just --list

# Show all the setup scripts in justfile
help:
  @just --list

# Reinstall project from scratch
restart-project:
  @echo "Reinstalling Project...💿"
  @just clean-data
  @rm -rf "{{venv_dir}}"
  @just install
  @echo "Reinstalled Project ✅"

# Clean up data simulation directory
clean-data:
  @echo "Cleaning {{results_dir}} directory...💿"
  @if [ -d "{{results_dir}}" ]; then rm -rf {{results_dir}}/*; fi
  @echo "Clean Project ✅"

# Clean up /var/log directory
clean-log:
  @echo "Cleaning {{results_dir}} directory...💿"
  @if [ -d "{{varlog}}" ]; then rm -rf {{varlog}}/*; fi
  @echo "Clean Project ✅"

# Ensure uv is installed, or install it via the official standalone script
ensure-uv:
  @if ! command -v uv >/dev/null 2>&1; then \
    echo "uv not found. Installing uv... ⚙️"; \
    curl -LsSf https://astral.sh/uv/install.sh | sh; \
    echo "uv installed successfully! 🎉"; \
    echo "⚠️ Note: You may need to restart your terminal or source your profile if 'uv' isn't recognized immediately."; \
  else \
    echo "uv is already installed. ✅"; \
  fi

# Update your install recipe to depend on ensure-uv
install: ensure-uv
  @echo "Synchronizing project dependencies...💿"
  @if [ -f "pyproject.toml" ]; then \
    uv sync; \
  elif [ -f "requirements.txt" ]; then \
    echo "Found requirements.txt. Creating environment and initializing uv project...⚙️"; \
    uv init --app && uv add -r requirements.txt && uv sync; \
  else \
    echo "❌ Error: Neither pyproject.toml nor requirements.txt was found."; \
    exit 1; \
  fi
  @echo "Environment synced and ready ✅"

# Add a Python package (Usage: just add <package_name>)
add module:
  @echo "Adding module {{module}}...💿"
  @uv add {{module}}
  @echo "{{module}} added and environment updated ✅"

# Remove a Python package (Usage: just remove <package_name>)
remove module:
  @echo "Removing module {{module}}...💿"
  @uv remove {{module}}
  @echo "{{module}} removed and environment updated ✅"

# Start the main GUI software
start:
  @uv run {{main_gui_app}}

# Simple runtime of a module (Usage: just run <script.py>)
run module:
  @echo "Running {{module}}...💿"
  @time uv run python {{module}}
  @echo "Finished ...✅"

# Run a module or package in debug mode
debug module:
  @echo "Running {{module}}...💿"
  @time uv run python -m {{module}} --log DEBUG
  @echo "Finished ...✅"

# Run a module using the Scalene profiler
profiler module:
  @echo "Running {{module}}...💿"
  @time uv run python -m scalene {{module}}
  @echo "Finished ...✅"

# Delete the project and backup results
delete-project:
  @echo "Deleting Project...💿"
  @just backup-project
  @just backup-results
  @rm -rf {{venv_dir}}
  @echo "Project deleted ✅"

# Backup project into a zip file
backup-project:
  @echo "Backing up project...💿"
  @mkdir -p {{backup_project_dir}}
  @zip -r project_backup_$(whoami)_$(date +%Y-%m-%d).zip . -x "{{venv_dir}}/*" ".git/*" "*__pycache__/*" ".vscode/*" "var/*"
  @mv project_backup_$(whoami)_$(date +%Y-%m-%d).zip {{backup_project_dir}}
  @tree -a -I 'venv|.venv|.git|.vscode|__pycache__|var/|results/' > project_structure.txt
  @echo "Backed up complete ✅"
  @just backup-results

# Backup results into a zip file
backup-results:
  @echo "Backing up results...💿"
  @mkdir -p {{backup_results_dir}}
  @zip -r results_backup_$(whoami)_$(date +%Y-%m-%d).zip {{results_dir}}
  @mv results_backup_$(whoami)_$(date +%Y-%m-%d).zip {{backup_results_dir}}
  @echo "Backed up complete ✅"

# Build standalone software
build-bin:
  @echo "Building Binary Linux (direct method)...💿"
  @time uv run pyinstaller --onefile \
    --windowed \
    --hidden-import=numpy.core._multiarray_umath \
    --hidden-import=dask \
    --hidden-import=xsdata_pydantic_basemodel \
    --hidden-import=sklearn.utils._cython_blas \
    --collect-all aicsimageio \
    --icon={{icon}} \
    --collect-all PyQt5 \
    {{main_gui_app}}
  @echo "Built complete ✅"

# Run all images `just docker-image -j 3`
docker-image: docker-image-linux docker-image-mac docker-image-windows

# Build the docker image for Linux
docker-image-linux:
  @echo "Buiding docker-image Linux...💿"
  @docker build -f Dockerfile.linux -t {{main_bin}}:linux .
  @docker save -o {{main_bin}}-linux.zip {{main_bin}}:linux
  @echo "Built complete ✅"

# Build the docker image for Mac-OSX
docker-image-mac:
  @echo "Buiding docker-image Mac...💿"
  @docker build -f Dockerfile.mac -t {{main_bin}}:mac .
  @docker save -o {{main_bin}}-mac.zip {{main_bin}}:mac
  @echo "Built complete ✅"

# Build the docker image for Windows
docker-image-windows:
  @echo "Buiding docker-image Windows...💿"
  @docker build -f Dockerfile.windows -t {{main_bin}}:windows .
  @docker save -o {{main_bin}}-windows.zip {{main_bin}}:windows
  @echo "Built complete ✅"

# Run the container for linux
docker-run-linux:
  @echo "Running docker-image Linux...💿"
  @docker run -v $(pwd)/output:/build {{main_bin}}:linux
  @echo "End of Container ✅"

# Run the container for Mac-OSX
docker-run-mac:
  @echo "Running docker-image Mac...💿"
  @docker run -v $(pwd)/output:/build {{main_bin}}:mac
  @echo "End of Container ✅"

# Run the container for Windows
docker-run-windows:
  @echo "Running docker-image Windows...💿"
  @docker run -v $(pwd)/output:/build {{main_bin}}:windows
  @echo "End of Container ✅"