# Justfile

# Variables
today := `date +'%e-%b-%y_%H-%M-%S'`
version := "0.0.1"

venv_dir := "venv"
# venv_pip := "venv/bin/pip"

pypy_venv_dir := "pypy-venv"

requirements := "requirements.txt"
results_dir := "results/simulation/"
backup_results_dir := "var/backup/results"
varlog := "var/log/"
backup_project_dir := "var/backup/project"

main_file_1 := "auto_roi_criteria_v_dataset.py"
main_file_2 := "auto_roi_criteria_v_window_size.py"
main_build := "auto_roi_calculator.py"
icon := "art/icon/teb_icon.ico"

# TO DO
# Show operating system
# show-os:
# 	@echo "Operating System: {{os}}"

# Reinstall project from scratch
restart-project:
	@echo "Reinstalling Project...💿"
	@just clean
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

# Install Python dependencies
install:
	@echo "Installing Python dependencies...💿"
	@python3 -m venv {{venv_dir}}
	@mkdir -p {{results_dir}}
	@mkdir -p {{varlog}}
	@{{venv_dir}}/bin/pip install --upgrade pip
	@{{venv_dir}}/bin/pip install -r {{requirements}}
	@echo "Python dependencies installed  ✅"

# Add Python module
add module:
	@echo "Adding module...💿"
	@{{venv_dir}}/bin/pip install {{module}}
	@echo "{{module}} added to the project ✅"
	just update-requirements

# Update Python dependencies
update-requirements:
	@echo "Updating Python dependencies...💿"
	@{{venv_dir}}/bin/pip freeze > {{requirements}}
	@echo "Python dependencies updated ✅"

# Show all the setup scripts in justfile
help:
	@just --list

#start the software
start:
	{{venv_dir}}/bin/python3 gui.py

# Simple runtime of module
run module:
	@echo "Running  {{module}}...💿";
	@time {{venv_dir}}/bin/python3 {{module}}
	@echo "Finished ...✅";

# Run module in debug mode
debug module:
	@echo "Running  {{module}}...💿"
	@time {{venv_dir}}/bin/python3 -m {{module}} --log DEBUG
	@echo "Finished ...✅"

# Run module in scalene-profiler
profiler module:
	@echo "Running  {{module}}...💿";
	@time {{venv_dir}}/bin/python3 -m scalene {{module}}
	@echo "Finished ...✅";

# Delete the project and backup results
delete-project:
	@echo "Deleting Project...💿"
	@just backup-project
	@just backup-results
	@rm -rf {{venv_dir}}
	@echo "Project deleted ✅"

# Backup results into a zip file
backup-project:
	@echo "Backing up project...💿"
	@mkdir -p {{backup_project_dir}}
	@zip -r project_backup_$(whoami)_$(date +%Y-%m-%d).zip . -x "{{venv_dir}}/*" "{{pypy_venv_dir}}/*" ".git/*" "*__pycache__/*" ".vscode/*" "var/*"
	@mv project_backup_$(whoami)_$(date +%Y-%m-%d).zip {{backup_project_dir}}
	@tree -a -I 'venv|.git|.vscode|__pycache__|pypy-env|var/|results/simulation/' > project_structure.txt
	@echo "Backed up complete ✅"
	just backup-results

# Backup results into a zip file
backup-results:
	@echo "Backing up results...💿"
	@mkdir -p {{backup_results_dir}}
	@zip -r results_backup_$(whoami)_$(date +%Y-%m-%d).zip {{results_dir}}
	@mv results_backup_$(whoami)_$(date +%Y-%m-%d).zip {{backup_results_dir}}
	@echo "Backed up complete ✅"

# Build standalone software
# build:
# 	@echo "Building...💿"
# 	@sudo apt update
# 	@sudo apt install patchelf

# 	@{{venv}}/bin/python3 -m nuitka --standalone --enable-plugin=pyqt6 --nofollow-import-to=dask --include-package=lib --include-package-data=lib auto_roi_calculator.py
# 	@echo "Built complete ✅"


# nuitka --standalone\
#   --enable-plugin=dill-compat\
# 	--enable-plugin=pyqt6\
# 	--nofollow-import-to=dask \
#   --include-package=xsdata_pydantic_basemodel\
# 	--follow-imports\
# 	auto_roi_calculator.py

# There is a bug on log level here
# Run main scripts
# run module log_level="":
# 	@echo "Running  {{module}}...💿";
# 	@LOG_FLAG=""; \
# 	if [ -n "{{log_level}}" ]; then \
# 		LOG_FLAG="--log {{log_level}}"; fi; \
# 		(time {{venv_dir}}/bin/python {{module}} ${LOG_FLAG});
# 	@echo "Finished ...✅";

# Run with PyPy
# pypy:
# 	@echo "Running Python script with PyPy...💿"
# 	@time {{venv_dir}}/bin/python -m pypy3 {{main_file_1}}
# 	@echo "\n"
# 	@time {{venv_dir}}/bin/python -m pypy3 {{main_file_2}}
# 	@echo "Python script run with PyPy ✅"

# python3 -m nuitka \
# 	--standalone \
# 	--include-package=lib \
# 	--include-package-data=lib \
# 	--enable-plugin=pyqt6 \
# 	--enable-plugin=dill-compat \
# 	--include-module=dask \
# 	auto_roi_calculator.py


# run pypy3