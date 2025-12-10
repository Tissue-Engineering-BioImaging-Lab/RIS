#!/usr/bin/env bash

# Variables
TODAY=$(date +'%e-%b-%y_%H-%M-%S')
VERSION="0.0.1"
VENV_DIR="venv"
PYPY_VENV_DIR="pypy-venv"
REQUIREMENTS="requirements.txt"
RESULTS_DIR="results/simulation/"
BACKUP_RESULTS_DIR="var/backup/results"
VARLOG="var/log/"
BACKUP_PROJECT_DIR="var/backup/project"
MAIN_FILE_1="auto_roi_criteria_v_dataset.py"
MAIN_FILE_2="auto_roi_criteria_v_window_size.py"
MAIN_GUI_APP="gui.py"
MAIN_BIN="bin"
ICON="art/icon/teb_icon.ico"
DOCKERFILE_LINUX="Dockerfile.linux"
DOCKERFILE_MACOSX="Dockerfile.macosx"
DOCKERFILE_WINDOWS="Dockerfile.windows"
PLATFORM_LINUX="linux/amd64"
PLATFORM_MACOSX="darwin/amd64"
PLATFORM_WINDOWS="windows/amd64"

# Function to show help
help() {
  echo "Available commands:"
  echo "  restart-project       - Reinstall project from scratch"
  echo "  clean-data           - Clean up data simulation directory"
  echo "  clean-log            - Clean up /var/log directory"
  echo "  install              - Install Python dependencies"
  echo "  add <module>         - Add Python module"
  echo "  remove <module>      - Remove Python module"
  echo "  update-requirements  - Update Python dependencies"
  echo "  start                - Start the software"
  echo "  run <module>         - Simple runtime of module"
  echo "  debug <module>       - Run module in debug mode"
  echo "  profiler <module>    - Run module in scalene-profiler"
  echo "  delete-project       - Delete the project and backup results"
  echo "  backup-project       - Backup project into a zip file"
  echo "  backup-results       - Backup results into a zip file"
  echo "  build-bin            - Build standalone software"
  echo "  docker-image         - Build all docker images in parallel"
  echo "  docker-linux         - Build docker image for Linux"
  echo "  docker-mac           - Build docker image for Mac-OSX"
  echo "  docker-windows       - Build docker image for Windows"
  echo "  docker-run-linux     - Run the container for Linux"
  echo "  docker-run-mac       - Run the container for Mac-OSX"
  echo "  docker-run-windows   - Run the container for Windows"
}

# Reinstall project from scratch
restart-project() {
  echo "Reinstalling Project... "
  clean-data
  rm -rf "$VENV_DIR"
  install
  echo "Reinstalled Project "
}

# Clean up data simulation directory
clean-data() {
  echo "Cleaning $RESULTS_DIR directory... "
  if [ -d "$RESULTS_DIR" ]; then
    rm -rf "$RESULTS_DIR"/*
  fi
  echo "Clean Project "
}

# Clean up /var/log directory
clean-log() {
  echo "Cleaning $VARLOG directory... "
  if [ -d "$VARLOG" ]; then
    rm -rf "$VARLOG"/*
  fi
  echo "Clean Project "
}

# Install Python dependencies
install() {
  echo "Installing Python dependencies... "
  python3 -m venv "$VENV_DIR"
  mkdir -p "$RESULTS_DIR"
  mkdir -p "$VARLOG"
  "$VENV_DIR/bin/pip" install --upgrade pip
  "$VENV_DIR/bin/pip" install -r "$REQUIREMENTS"
  echo "Python dependencies installed "
}

# Add Python module
add() {
  local MODULE=$1
  if [ -z "$MODULE" ]; then
    echo "Error: Module name required"
    exit 1
  fi
  echo "Adding module... "
  "$VENV_DIR/bin/pip" install "$MODULE"
  echo "$MODULE added to the project "
  update-requirements
}

# Remove Python module
remove() {
  local MODULE=$1
  if [ -z "$MODULE" ]; then
    echo "Error: Module name required"
    exit 1
  fi
  echo "Removing module... "
  "$VENV_DIR/bin/pip" uninstall -y "$MODULE"
  echo "$MODULE removed from the project "
  update-requirements
}

# Update Python dependencies
update-requirements() {
  echo "Updating Python dependencies... "
  "$VENV_DIR/bin/pip" freeze > "$REQUIREMENTS"
  echo "Python dependencies updated "
}

# Start the software
start() {
  "$VENV_DIR/bin/python3" "$MAIN_GUI_APP"
}

# Simple runtime of module
run() {
  local MODULE=$1
  if [ -z "$MODULE" ]; then
    echo "Error: Module name required"
    exit 1
  fi
  echo "Running $MODULE... "
  time "$VENV_DIR/bin/python3" "$MODULE"
  echo "Finished ... "
}

# Run module in debug mode
debug() {
  local MODULE=$1
  if [ -z "$MODULE" ]; then
    echo "Error: Module name required"
    exit 1
  fi
  echo "Running $MODULE... "
  time "$VENV_DIR/bin/python3" -m "$MODULE" --log DEBUG
  echo "Finished ... "
}

# Run module in scalene-profiler
profiler() {
  local MODULE=$1
  if [ -z "$MODULE" ]; then
    echo "Error: Module name required"
    exit 1
  fi
  echo "Running $MODULE... "
  time "$VENV_DIR/bin/python3" -m scalene "$MODULE"
  echo "Finished ... "
}

# Delete the project and backup results
delete-project() {
  echo "Deleting Project... "
  backup-project
  backup-results
  rm -rf "$VENV_DIR"
  echo "Project deleted "
}

# Backup project into a zip file
backup-project() {
  echo "Backing up project... "
  mkdir -p "$BACKUP_PROJECT_DIR"
  local BACKUP_FILE="project_backup_$(whoami)_$(date +%Y-%m-%d).zip"
  zip -r "$BACKUP_FILE" . -x "$VENV_DIR/*" "$PYPY_VENV_DIR/*" ".git/*" ".vscode/*" "__pycache__/*" "var/*" "results/simulation/"
  mv "$BACKUP_FILE" "$BACKUP_PROJECT_DIR"
  tree -a -I 'venv|.git|.vscode|__pycache__|pypy-env|var/|results/simulation/' > project_structure.txt
  echo "Backed up complete "
  backup-results
}

# Backup results into a zip file
backup-results() {
  echo "Backing up results... "
  mkdir -p "$BACKUP_RESULTS_DIR"
  local BACKUP_FILE="results_backup_$(whoami)_$(date +%Y-%m-%d).zip"
  zip -r "$BACKUP_FILE" "$RESULTS_DIR"
  mv "$BACKUP_FILE" "$BACKUP_RESULTS_DIR"
  echo "Backed up complete "
}

# Build standalone software
build-bin() {
  echo "Building Binary Linux (direct method)... "
  time pyinstaller --onefile \
    --windowed \
    --hidden-import=numpy.core._multiarray_umath \
    --hidden-import=dask \
    --hidden-import=xsdata_pydantic_basemodel \
    --hidden-import=sklearn.utils._cython_blas \
    --collect-all aicsimageio \
    --icon="$ICON" \
    --collect-all PyQt5 \
    "$MAIN_GUI_APP"
  echo "Built complete "
}

# Build all docker images in parallel
docker-image() {
  echo "Building all docker images in parallel... "
  docker-linux &
  docker-mac &
  docker-windows &
  wait
  echo "All docker images built "
}

# Build the docker image for Linux
docker-linux() {
  echo "Building docker-image Linux... "
  docker build --platform "$PLATFORM_LINUX" -t "$MAIN_BIN:linux" .
  echo "Built complete "
}

# Build the docker image for Mac-OSX
docker-mac() {
  echo "Building docker-image Mac... "
  docker build --platform "$PLATFORM_MACOSX" -t "$MAIN_BIN:mac" .
  echo "Built complete "
}

# Build the docker image for Windows
docker-windows() {
  echo "Building docker-image Windows... "
  docker build --platform "$PLATFORM_WINDOWS" -t "$MAIN_BIN:windows" .
  echo "Built complete "
}

# Run the container for Linux
docker-run-linux() {
  echo "Running docker-image Linux... "
  docker run -v "$(pwd)/output:/build-output" "$MAIN_BIN:linux"
  echo "End of Container "
}

# Run the container for Mac-OSX
docker-run-mac() {
  echo "Running docker-image Mac... "
  docker run -v "$(pwd)/output:/build-output" "$MAIN_BIN:mac"
  echo "End of Container "
}

# Run the container for Windows
docker-run-windows() {
  echo "Running docker-image Windows... "
  docker run -v "$(pwd)/output:/build-output" "$MAIN_BIN:windows"
  echo "End of Container "
}

# Main script logic
case "$1" in
  help)
    help
    ;;
  restart-project)
    restart-project
    ;;
  clean-data)
    clean-data
    ;;
  clean-log)
    clean-log
    ;;
  install)
    install
    ;;
  add)
    add "$2"
    ;;
  remove)
