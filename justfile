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

sep := "\n<----------------------------------------------------------------->\n"

# TO DO
# Show operating system
# show-os:
# 	@echo "Operating System: {{os}}"

# Reinstall project from scratch
restart-project:
	@echo " {{sep}} Reinstalling Project...💿 {{sep}} "
	@just clean
	@rm -rf "{{venv_dir}}"
	@just install
	@echo " {{sep}} Reinstalled Project ✅ {{sep}} "

# Clean up data simulation directory
clean-data:
	@echo " {{sep}} Cleaning {{results_dir}} directory...💿 {{sep}} "
	@if [ -d "{{results_dir}}" ]; then rm -rf {{results_dir}}/*; fi
	@echo " {{sep}} Clean Project ✅ {{sep}} "

# Clean up /var/log directory
clean-log:
	@echo " {{sep}} Cleaning {{results_dir}} directory...💿 {{sep}} "
	@if [ -d "{{varlog}}" ]; then rm -rf {{varlog}}/*; fi
	@echo " {{sep}} Clean Project ✅ {{sep}} "

# Install Python dependencies
install:
	@echo " {{sep}} Installing Python dependencies...💿 {{sep}} "
	@python3 -m venv {{venv_dir}}
	@mkdir -p {{results_dir}}
	@mkdir -p {{varlog}}
	@{{venv_dir}}/bin/pip install --upgrade pip
	@{{venv_dir}}/bin/pip install -r {{requirements}}
	@echo " {{sep}} Python dependencies installed  ✅ {{sep}}"

# Add Python module
add module:
	@echo " {{sep}} Adding module...💿 {{sep}} "
	@{{venv_dir}}/bin/pip install {{module}}
	@echo " {{sep}} {{module}} added to the project ✅ {{sep}}"
	just update-requirements

# Update Python dependencies
update-requirements:
	@echo " {{sep}} Updating Python dependencies...💿 {{sep}} "
	@{{venv_dir}}/bin/pip freeze > {{requirements}}
	@echo " {{sep}} Python dependencies updated ✅ {{sep}}"

# Show all the setup scripts in justfile
help:
	@just --list

#start the software
start:
	{{venv_dir}}/bin/python3 gui.py

# Simple runtime of module
run module:
	@echo " {{sep}} Running  {{module}}...💿 {{sep}} ";
	@time {{venv_dir}}/bin/python3 {{module}}
	@echo " {{sep}} Finished ...✅ {{sep}} ";

# Run module in scalene-profiler
debug module:
	@echo " {{sep}} Running  {{module}}...💿 {{sep}} ";
	@time {{venv_dir}}/bin/python3 -m scalene {{module}}
	@echo " {{sep}} Finished ...✅ {{sep}} ";

# Delete the project and backup results
delete-project:
	@echo " {{sep}} Deleting Project...💿 {{sep}} "
	@just backup-project
	@just backup-results
	@rm -rf {{venv_dir}}
	@echo " {{sep}} Project deleted ✅ {{sep}} "

# Backup results into a zip file
backup-project:
	@echo " {{sep}} Backing up project...💿 {{sep}} "
	@mkdir -p {{backup_project_dir}}
	@zip -r project_backup_$(whoami)_$(date +%Y-%m-%d).zip . -x "{{venv_dir}}/*" "{{pypy_venv_dir}}/*" ".git/*" "*__pycache__/*" ".vscode/*" "var/*"
	@mv project_backup_$(whoami)_$(date +%Y-%m-%d).zip {{backup_project_dir}}
	@tree -a -I 'venv|.git|.vscode|__pycache__|pypy-env|var/|results/simulation/' > project_structure.txt
	@echo " {{sep}} Backed up complete ✅ {{sep}} "
	just backup-results

# Backup results into a zip file
backup-results:
	@echo " {{sep}} Backing up results...💿 {{sep}} "
	@mkdir -p {{backup_results_dir}}
	@zip -r results_backup_$(whoami)_$(date +%Y-%m-%d).zip {{results_dir}}
	@mv results_backup_$(whoami)_$(date +%Y-%m-%d).zip {{backup_results_dir}}
	@echo " {{sep}} Backed up complete ✅ {{sep}} "

# Build standalone software
# build:
# 	@echo " {{sep}} Building...💿 {{sep}} "
# 	@sudo apt update
# 	@sudo apt install patchelf

# 	@{{venv}}/bin/python3 -m nuitka --standalone --enable-plugin=pyqt6 --nofollow-import-to=dask --include-package=lib --include-package-data=lib auto_roi_calculator.py
# 	@echo " {{sep}} Built complete ✅ {{sep}} "

# python3 -m nuitka --standalone --follow-imports --include-package=lib --include-package-data=lib --enable-plugin=pyqt6 auto_roi_calculator.py

# There is a bug on log level here
# Run main scripts
# run module log_level="":
# 	@echo " {{sep}} Running  {{module}}...💿 {{sep}} ";
# 	@LOG_FLAG=""; \
# 	if [ -n "{{log_level}}" ]; then \
# 		LOG_FLAG="--log {{log_level}}"; fi; \
# 		(time {{venv_dir}}/bin/python {{module}} ${LOG_FLAG});
# 	@echo " {{sep}} Finished ...✅ {{sep}} ";

# Run with PyPy
# pypy:
# 	@echo " {{sep}} Running Python script with PyPy...💿 {{sep}} "
# 	@time {{venv_dir}}/bin/python -m pypy3 {{main_file_1}}
# 	@echo "\n"
# 	@time {{venv_dir}}/bin/python -m pypy3 {{main_file_2}}
# 	@echo " {{sep}} Python script run with PyPy ✅ {{sep}} "

# python3 -m nuitka \
# 	--standalone \
# 	--include-package=lib \
# 	--include-package-data=lib \
# 	--enable-plugin=pyqt6 \
# 	--enable-plugin=dill-compat \
# 	--include-module=dask \
# 	auto_roi_calculator.py


# run pypy3