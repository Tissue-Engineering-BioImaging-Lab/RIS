# Variables
$TODAY = Get-Date -Format "d-MMM-yy_HH-mm-ss"
$VERSION = "0.0.1"
$VENV_DIR = "venv"
$PYPY_VENV_DIR = "pypy-venv"
$REQUIREMENTS = "requirements.txt"
$RESULTS_DIR = "results/simulation/"
$BACKUP_RESULTS_DIR = "var/backup/results"
$VARLOG = "var/log/"
$BACKUP_PROJECT_DIR = "var/backup/project"
$MAIN_FILE_1 = "auto_roi_criteria_v_dataset.py"
$MAIN_FILE_2 = "auto_roi_criteria_v_window_size.py"
$MAIN_GUI_APP = "gui.py"
$MAIN_BIN = "bin"
$ICON = "art/icon/teb_icon.ico"
$DOCKERFILE_LINUX = "Dockerfile.linux"
$DOCKERFILE_MACOSX = "Dockerfile.macosx"
$DOCKERFILE_WINDOWS = "Dockerfile.windows"
$PLATFORM_LINUX = "linux/amd64"
$PLATFORM_MACOSX = "darwin/amd64"
$PLATFORM_WINDOWS = "windows/amd64"

# Function to show help
function Show-Help {
	Write-Host "Available commands:"
	Write-Host "  Restart-Project       - Reinstall project from scratch"
	Write-Host "  Clean-Data           - Clean up data simulation directory"
	Write-Host "  Clean-Log            - Clean up /var/log directory"
	Write-Host "  Install              - Install Python dependencies"
	Write-Host "  Add-Module <module>  - Add Python module"
	Write-Host "  Remove-Module <module> - Remove Python module"
	Write-Host "  Update-Requirements  - Update Python dependencies"
	Write-Host "  Start                - Start the software"
	Write-Host "  Run-Module <module>  - Simple runtime of module"
	Write-Host "  Debug-Module <module> - Run module in debug mode"
	Write-Host "  Profiler-Module <module> - Run module in scalene-profiler"
	Write-Host "  Delete-Project       - Delete the project and backup results"
	Write-Host "  Backup-Project       - Backup project into a zip file"
	Write-Host "  Backup-Results       - Backup results into a zip file"
	Write-Host "  Build-Bin            - Build standalone software"
	Write-Host "  Docker-Image         - Build all docker images in parallel"
	Write-Host "  Docker-Linux         - Build docker image for Linux"
	Write-Host "  Docker-Mac           - Build docker image for Mac-OSX"
	Write-Host "  Docker-Windows       - Build docker image for Windows"
	Write-Host "  Docker-Run-Linux     - Run the container for Linux"
	Write-Host "  Docker-Run-Mac       - Run the container for Mac-OSX"
	Write-Host "  Docker-Run-Windows   - Run the container for Windows"
}

# Reinstall project from scratch
function Restart-Project {
	Write-Host "Reinstalling Project...💿"
	Clean-Data
	if (Test-Path $VENV_DIR) {
			Remove-Item -Recurse -Force $VENV_DIR
	}
	Install
	Write-Host "Reinstalled Project ✅"
}

# Clean up data simulation directory
function Clean-Data {
	Write-Host "Cleaning $RESULTS_DIR directory...💿"
	if (Test-Path $RESULTS_DIR) {
			Remove-Item -Recurse -Force "$RESULTS_DIR\*"
	}
	Write-Host "Clean Project ✅"
}

# Clean up /var/log directory
function Clean-Log {
	Write-Host "Cleaning $VARLOG directory...💿"
	if (Test-Path $VARLOG) {
		Remove-Item -Recurse -Force "$VARLOG\*"
	}
	Write-Host "Clean Project ✅"
}

# Install Python dependencies
function Install {
	Write-Host "Installing Python dependencies...💿"
	python -m venv $VENV_DIR
	New-Item -ItemType Directory -Force -Path $RESULTS_DIR | Out-Null
	New-Item -ItemType Directory -Force -Path $VARLOG | Out-Null
	& "$VENV_DIR\Scripts\pip.exe" install --upgrade pip
	& "$VENV_DIR\Scripts\pip.exe" install -r $REQUIREMENTS
	Write-Host "Python dependencies installed ✅"
}

# Add Python module
function Add-Module {
	param([string]$Module)
	if ([string]::IsNullOrEmpty($Module)) {
		Write-Host "Error: Module name required"
		exit 1
	}
	Write-Host "Adding module...💿"
	& "$VENV_DIR\Scripts\pip.exe" install $Module
	Write-Host "$Module added to the project ✅"
	Update-Requirements
}

# Remove Python module
function Remove-Module {
	param([string]$Module)
	if ([string]::IsNullOrEmpty($Module)) {
		Write-Host "Error: Module name required"
		exit 1
	}
	Write-Host "Removing module...💿"
	& "$VENV_DIR\Scripts\pip.exe" uninstall -y $Module
	Write-Host "$Module removed from the project ✅"
	Update-Requirements
}

# Update Python dependencies
function Update-Requirements {
	Write-Host "Updating Python dependencies...💿"
	& "$VENV_DIR\Scripts\pip.exe" freeze | Out-File -Encoding UTF8 $REQUIREMENTS
	Write-Host "Python dependencies updated ✅"
}

# Start the software
function Start {
	& "$VENV_DIR\Scripts\python.exe" $MAIN_GUI_APP
}

# Simple runtime of module
function Run-Module {
	param([string]$Module)
	if ([string]::IsNullOrEmpty($Module)) {
		Write-Host "Error: Module name required"
		exit 1
	}
	Write-Host "Running $Module...💿"
	Measure-Command { & "$VENV_DIR\Scripts\python.exe" $Module }
	Write-Host "Finished ...✅"
}

# Run module in debug mode
function Debug-Module {
	param([string]$Module)
	if ([string]::IsNullOrEmpty($Module)) {
		Write-Host "Error: Module name required"
		exit 1
	}
	Write-Host "Running $Module...💿"
	Measure-Command { & "$VENV_DIR\Scripts\python.exe" -m $Module --log DEBUG }
	Write-Host "Finished ...✅"
}

# Run module in scalene-profiler
function Profiler-Module {
	param([string]$Module)
	if ([string]::IsNullOrEmpty($Module)) {
		Write-Host "Error: Module name required"
		exit 1
	}
	Write-Host "Running $Module...💿"
	Measure-Command { & "$VENV_DIR\Scripts\python.exe" -m scalene $Module }
	Write-Host "Finished ...✅"
}

# Delete the project and backup results
function Delete-Project {
	Write-Host "Deleting Project...💿"
	Backup-Project
	Backup-Results
	if (Test-Path $VENV_DIR) {
		Remove-Item -Recurse -Force $VENV_DIR
	}
	Write-Host "Project deleted ✅"
}

# Backup project into a zip file
function Backup-Project {
	Write-Host "Backing up project...💿"
	New-Item -ItemType Directory -Force -Path $BACKUP_PROJECT_DIR | Out-Null

	$DATE = Get-Date -Format "yyyy-MM-dd"
	$USERNAME = $env:USERNAME
	$BACKUP_FILE = "project_backup_${USERNAME}_${DATE}.zip"

	$ExcludeDirs = @($VENV_DIR, $PYPY_VENV_DIR, ".git", "__pycache__", ".vscode", "var")
	$FilesToZip = Get-ChildItem -Path . -Recurse | Where-Object {
		$item = $_
		-not ($ExcludeDirs | ForEach-Object { $item.FullName -like "*\$_\*" -or $item.Name -eq $_ } | Where-Object { $_ })
	}

	Compress-Archive -Path $FilesToZip.FullName -DestinationPath $BACKUP_FILE -Force
	Move-Item -Path $BACKUP_FILE -Destination $BACKUP_PROJECT_DIR -Force

	# Tree equivalent (requires tree command or alternative)
	if (Get-Command tree -ErrorAction SilentlyContinue) {
			tree /F /A > project_structure.txt
	} else {
			Get-ChildItem -Recurse | Out-File project_structure.txt
	}

	Write-Host "Backed up complete ✅"
	Backup-Results
}

# Backup results into a zip file
function Backup-Results {
	Write-Host "Backing up results...💿"
	New-Item -ItemType Directory -Force -Path $BACKUP_RESULTS_DIR | Out-Null

	$DATE = Get-Date -Format "yyyy-MM-dd"
	$USERNAME = $env:USERNAME
	$BACKUP_FILE = "results_backup_${USERNAME}_${DATE}.zip"

	if (Test-Path $RESULTS_DIR) {
			Compress-Archive -Path $RESULTS_DIR -DestinationPath $BACKUP_FILE -Force
			Move-Item -Path $BACKUP_FILE -Destination $BACKUP_RESULTS_DIR -Force
	}

	Write-Host "Backed up complete ✅"
}

# Build standalone software
function Build-Bin {
	Write-Host "Building Binary (direct method)...💿"
	Measure-Command {
		pyinstaller --onefile `
			--windowed `
			--hidden-import=numpy.core._multiarray_umath `
			--hidden-import=dask `
			--hidden-import=xsdata_pydantic_basemodel `
			--hidden-import=sklearn.utils._cython_blas `
			--collect-all aicsimageio `
			--icon=$ICON `
			--collect-all PyQt5 `
			$MAIN_GUI_APP
	}
	Write-Host "Built complete ✅"
}

# Build all docker images in parallel
function Docker-Image {
	Write-Host "Building all docker images in parallel...💿"

	$jobs = @()
	$jobs += Start-Job -ScriptBlock { docker build --platform linux/amd64 -t bin:linux . }
	$jobs += Start-Job -ScriptBlock { docker build --platform darwin/amd64 -t bin:mac . }
	$jobs += Start-Job -ScriptBlock { docker build --platform windows/amd64 -t bin:windows . }

	$jobs | Wait-Job | Receive-Job
	$jobs | Remove-Job

	Write-Host "All docker images built ✅"
}

# Build the docker image for Linux
function Docker-Linux {
	Write-Host "Building docker-image Linux...💿"
	docker build --platform $PLATFORM_LINUX -t "${MAIN_BIN}:linux" .
	Write-Host "Built complete ✅"
}

# Build the docker image for Mac-OSX
function Docker-Mac {
	Write-Host "Building docker-image Mac...💿"
	docker build --platform $PLATFORM_MACOSX -t "${MAIN_BIN}:mac" .
	Write-Host "Built complete ✅"
}

# Build the docker image for Windows
function Docker-Windows {
	Write-Host "Building docker-image Windows...💿"
	docker build --platform $PLATFORM_WINDOWS -t "${MAIN_BIN}:windows" .
	Write-Host "Built complete ✅"
}

# Run the container for Linux
function Docker-Run-Linux {
	Write-Host "Running docker-image Linux...💿"
	docker run -v "${PWD}/output:/build-output" "${MAIN_BIN}:linux"
	Write-Host "End of Container ✅"
}

# Run the container for Mac-OSX
function Docker-Run-Mac {
	Write-Host "Running docker-image Mac...💿"
	docker run -v "${PWD}/output:/build-output" "${MAIN_BIN}:mac"
	Write-Host "End of Container ✅"
}

# Run the container for Windows
function Docker-Run-Windows {
	Write-Host "Running docker-image Windows...💿"
	docker run -v "${PWD}/output:/build-output" "${MAIN_BIN}:windows"
	Write-Host "End of Container ✅"
}

# Main script logic
param(
	[Parameter(Position=0)]
	[string]$Command,

	[Parameter(Position=1)]
	[string]$Argument
)

switch ($Command) {
	"help" { Show-Help }
	"restart-project" { Restart-Project }
	"clean-data" { Clean-Data }
	"clean-log" { Clean-Log }
	"install" { Install }
	"add" { Add-Module -Module $Argument }
	"remove" { Remove-Module -Module $Argument }
	"update-requirements" { Update-Requirements }
	"start" { Start }
	"run" { Run-Module -Module $Argument }
	"debug" { Debug-Module -Module $Argument }
	"profiler" { Profiler-Module -Module $Argument }
	"delete-project" { Delete-Project }
	"backup-project" { Backup-Project }
	"backup-results" { Backup-Results }
	"build-bin" { Build-Bin }
	"docker-image" { Docker-Image }
	"docker-linux" { Docker-Linux }
	"docker-mac" { Docker-Mac }
	"docker-windows" { Docker-Windows }
	"docker-run-linux" { Docker-Run-Linux }
	"docker-run-mac" { Docker-Run-Mac }
	"docker-run-windows" { Docker-Run-Windows }
	default {
		Write-Host "Unknown command: $Command"
		Write-Host "Run '.\project-setup.ps1 help' to see available commands"
		exit 1
	}
}