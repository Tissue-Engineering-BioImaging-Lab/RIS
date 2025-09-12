# Makefile for Python

# Variables
VENV_DIR = venv
REQUIREMENTS = requirements.txt
RESULTS_DIR = results
MAIN_1 = auto_roi_criteria_v_dataset.py
MAIN_2 = auto_roi_criteria_v_dataset.py

all: clean install run

.PHONY: all

clean:
	rm -rf $(RESULTS_DIR)/*.jpg
	rm -rf $(RESULTS_DIR)/*.tif

install: $(REQUIREMENTS)
	python3 -m venv $(VENV_DIR)
	$(VENV_DIR)/bin/pip install --upgrade pip
	$(VENV_DIR)/bin/pip install -r $(REQUIREMENTS)
	mkdir -p results

run:
	$(VENV_DIR)/bin/python $(MAIN_1)

update-requirements:
	$(VENV_DIR)/bin/pip freeze > $(REQUIREMENTS)