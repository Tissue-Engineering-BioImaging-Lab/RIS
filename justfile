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
main_cli_app := "cli.py"
main_bin := "bin"

icon := "art/icon/teb_icon.ico"

dockerfile-linux := "Dockerfile"

platform-linux := "linux/amd64"

# ==============================================================================
# = Development Recipies
# ==============================================================================
# Clean up /var/log directory
clean-log:
  @echo "Cleaning {{results_dir}} directory...💿"
  @if [ -d "{{varlog}}" ]; then rm -rf {{varlog}}/*; fi
  @echo "Clean Project ✅"
# ==============================================================================
# Add a Python package (Usage: just add <package_name>)
add module:
  @echo "Adding module {{module}}...💿"
  @uv add {{module}}
  @echo "{{module}} added and environment updated ✅"
# ==============================================================================
# Remove a Python package (Usage: just remove <package_name>)
remove module:
  @echo "Removing module {{module}}...💿"
  @uv remove {{module}}
  @echo "{{module}} removed and environment updated ✅"
# ==============================================================================
# Run the pytest suite with coverage over lib/
test:
  @uv run pytest --cov=lib --cov-report=term-missing -v
# ==============================================================================
# Run the slow AI-mode suite: real micro-sam checkpoint download + inference,
# plus the classic-vs-ai-mode performance/score benchmark (results/benchmark/)
test-ai-mode:
  @uv run pytest -m "slow" -v -s
# ==============================================================================
# Run a module or package in debug mode
debug module:
  @echo "Running {{module}}...💿"
  @time uv run python -m {{module}} --log DEBUG
  @echo "Finished ...✅"
# ==============================================================================
# Run a module using the Scalene profiler
profiler module:
  @echo "Running {{module}}...💿"
  @time uv run python -m scalene {{module}}
  @echo "Finished ...✅"
# ==============================================================================
# Delete the project and backup results
delete-project:
  @echo "Deleting Project...💿"
  @just backup-project
  @just backup-results
  @rm -rf {{venv_dir}}
  @echo "Project deleted ✅"
# ==============================================================================
# Backup project into a zip file
backup-project:
  @echo "Backing up project...💿"
  @mkdir -p {{backup_project_dir}}
  @zip -r project_backup_$(whoami)_$(date +%Y-%m-%d).zip . -x "{{venv_dir}}/*" ".git/*" "*__pycache__/*" ".vscode/*" "var/*"
  @mv project_backup_$(whoami)_$(date +%Y-%m-%d).zip {{backup_project_dir}}
  @tree -a -I 'venv|.venv|.git|.vscode|__pycache__|var/|results/' > project_structure.txt
  @echo "Backed up complete ✅"
  @just backup-results
# ==============================================================================
# Backup results into a zip file
backup-results:
  @echo "Backing up results...💿"
  @mkdir -p {{backup_results_dir}}
  @zip -r results_backup_$(whoami)_$(date +%Y-%m-%d).zip {{results_dir}}
  @mv results_backup_$(whoami)_$(date +%Y-%m-%d).zip {{backup_results_dir}}
  @echo "Backed up complete ✅"

# ==============================================================================
# = Execution Recipies
# ==============================================================================
# Show all the setup scripts in justfile
just:
  @just --list
# ==============================================================================
# Show all the setup scripts in justfile
help:
  @just --list
# ==============================================================================
# Reinstall project from scratch
restart-project:
  @echo "Reinstalling Project...💿"
  @just clean-data
  @rm -rf "{{venv_dir}}"
  @just install
  @echo "Reinstalled Project ✅"
# ==============================================================================
# Clean up data simulation directory
clean-data:
  @echo "Cleaning {{results_dir}} directory...💿"
  @if [ -d "{{results_dir}}" ]; then rm -rf {{results_dir}}/*; fi
  @echo "Clean Project ✅"
# ==============================================================================
# Bootstrap required tooling (just/docker/uv) then synchronize project deps
install: install_justfile install_docker install_uv install_project
# ==============================================================================
# Start the main GUI software (PyQt6 desktop app)
start-gui:
  @uv run {{main_gui_app}}
# ==============================================================================
# Start the Streamlit webfront (same computation, browser UI)
start-web:
  @uv run streamlit run webapp.py
# ==============================================================================
# Start the main CLI software
start-cli:
  @uv run {{main_cli_app}}
# ==============================================================================
# Simple runtime of a module (Usage: just run <script.py>)
run module:
  @echo "Running {{module}}...💿"
  @time uv run python {{module}}
  @echo "Finished ...✅"

# =============================================================================
# = Deployment Recipies
# =============================================================================
# Build binary standalone software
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
# ==============================================================================
# Build the docker image for Linux
build-docker-image:
  @echo "Buiding docker-image Linux...💿"
  @docker build -f Dockerfile.linux -t {{main_bin}}:linux .
  @docker save -o {{main_bin}}-linux.zip {{main_bin}}:linux
  @echo "Built complete ✅"
# ==============================================================================
# Run the container for linux
run-docker-image:
  @echo "Running docker-image Linux...💿"
  @docker run -v $(pwd)/output:/build {{main_bin}}:linux
  @echo "End of Container ✅"
# ==============================================================================
# Build both the webfront and core-computation images
docker-build-all: docker-build-webapp docker-build-core
# ==============================================================================
# Build the Streamlit webfront image
docker-build-webapp:
  @echo "Building saris-webapp docker image...💿"
  @docker build -f dockerfile/Dockerfile.webapp -t saris-webapp:latest .
  @echo "Built complete ✅"
# ==============================================================================
# Build the headless core-computation (batch auto-roi) image
docker-build-core:
  @echo "Building saris-core docker image...💿"
  @docker build -f dockerfile/Dockerfile.core -t saris-core:latest .
  @echo "Built complete ✅"
# ==============================================================================
# Run the webfront container, mounting ./input and ./output, on :8501
docker-run-webapp:
  @mkdir -p input output
  @echo "Running saris-webapp on http://localhost:8501 ...💿"
  @docker run --rm -p 8501:8501 -v $(pwd)/input:/app/input -v $(pwd)/output:/app/output saris-webapp:latest
# ==============================================================================
# Run the core-computation container once over ./input -> ./output
docker-run-core *args:
  @mkdir -p input output
  @echo "Running saris-core batch job...💿"
  @docker run --rm -v $(pwd)/input:/app/input -v $(pwd)/output:/app/output saris-core:latest {{args}}
  @echo "End of Container ✅"
# ==============================================================================
# Build both images then bring the webfront up in the background via compose
deploy: docker-build-all
  @docker compose up -d webapp
  @echo "Webfront deployed at http://localhost:8501 ✅"
# ==============================================================================
# Stop and remove the compose-managed containers
undeploy:
  @docker compose down

# =============================================================================
# = Installation
# =============================================================================

# Caveat worth knowing, not glossed over: install_justfile checks for and
# installs `just` itself - but you need `just` already on PATH to run any
# recipe in this file at all, including this one. It exists for chained
# completeness (e.g. re-running `just install` on a system that has an
# older/partial `just`) and for anyone copying this recipe's command
# directly, not as a true zero-`just` bootstrap - a brand new system still
# needs `just` installed by hand (or via the equivalent curl command below)
# before `just install` can run for the first time.
# ==============================================================================
# Ensure `just` is installed (see the caveat above), or install it via curl
install_justfile:
  @if ! command -v just >/dev/null 2>&1; then \
    echo "just not found. Installing just... ⚙️"; \
    curl --proto '=https' --tlsv1.2 -sSf https://just.systems/install.sh | bash -s -- --to ~/.local/bin; \
    echo "just installed successfully!"; \
    echo "⚠️ Note: You may need to restart your terminal or source your profile if 'just' isn't recognized immediately."; \
  else \
    echo "just is already installed. ✅"; \
  fi
# ==============================================================================
# Ensure Docker is installed (full system install via get.docker.com; needs sudo)
install_docker:
  @if ! command -v docker >/dev/null 2>&1; then \
    echo "docker not found. Installing docker... ⚙️"; \
    curl -fsSL https://get.docker.com -o /tmp/get-docker.sh; \
    sh /tmp/get-docker.sh; \
    rm -f /tmp/get-docker.sh; \
    echo "docker installed successfully!"; \
    echo "⚠️ Note: you may need to log out/in (or run 'newgrp docker') before your user can run docker without sudo."; \
  else \
    echo "docker is already installed. ✅"; \
  fi
# ==============================================================================
# Ensure uv is installed, or install it via the official standalone script
install_uv:
  @if ! command -v uv >/dev/null 2>&1; then \
    echo "uv not found. Installing uv... ⚙️"; \
    curl -LsSf https://astral.sh/uv/install.sh | sh; \
    echo "uv installed successfully!"; \
    echo "⚠️ Note: You may need to restart your terminal or source your profile if 'uv' isn't recognized immediately."; \
  else \
    echo "uv is already installed. ✅"; \
  fi
# ==============================================================================
# Synchronize the project's own Python dependencies (the actual install step)
install_project:
  @if ! command -v just >/dev/null 2>&1; then \
    echo "❌ Error: 'just' is not installed. Run 'just install_justfile' first."; \
    exit 1; \
  fi
  @if ! command -v docker >/dev/null 2>&1; then \
    echo "❌ Error: 'docker' is not installed. Run 'just install_docker' first."; \
    exit 1; \
  fi
  @if ! command -v uv >/dev/null 2>&1; then \
    echo "❌ Error: 'uv' is not installed. Run 'just install_uv' first."; \
    exit 1; \
  fi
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

# ==============================================================================
# = Documentation Recipes
# ==============================================================================
docs_source := "docs/source"
docs_build := "docs/build/html"
docs_port := "8000"
# ==============================================================================
# Build the Sphinx HTML exactly as the GitHub workflow does (warnings are errors)
docs-build:
  @echo "Building documentation...💿"
  @uv run sphinx-build -W --keep-going -b html {{docs_source}} {{docs_build}}
  @echo "Built {{docs_build}} ✅"
# ==============================================================================
# Build, then serve locally (Usage: just docs-serve [port]). Stop with Ctrl+C
docs-serve port=docs_port: docs-build
  @echo "Serving documentation at http://localhost:{{port}} (Ctrl+C to stop)"
  @uv run python -m http.server {{port}} --directory {{docs_build}}
# ==============================================================================
# Delete the built documentation
docs-clean:
  @rm -rf docs/build
  @echo "Documentation build removed ✅"
