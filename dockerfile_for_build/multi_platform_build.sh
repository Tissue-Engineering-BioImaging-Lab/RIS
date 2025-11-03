#!/bin/bash
# build.sh - Universal build script for Linux and macOS

set -e

echo "=== Auto ROI Calculator Build Script ==="
echo "Detected OS: $(uname -s)"

# Detect Python command
if command -v python3 &> /dev/null; then
    PYTHON_CMD=python3
elif command -v python &> /dev/null; then
    PYTHON_CMD=python
else
    echo "Error: Python not found"
    exit 1
fi

echo "Using Python: $PYTHON_CMD"

# Check Python version
PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | awk '{print $2}')
echo "Python version: $PYTHON_VERSION"

# Install dependencies
echo "Installing dependencies..."
$PYTHON_CMD -m pip install --upgrade pip
$PYTHON_CMD -m pip install -r requirements.txt
$PYTHON_CMD -m pip install pyinstaller

# Create version file
GIT_COMMIT=$(git rev-parse HEAD 2>/dev/null || echo "local")
GIT_BRANCH=$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo "local")
BUILD_DATE=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

echo "Creating version file..."
$PYTHON_CMD -c "import json; json.dump({'commit': '${GIT_COMMIT}'[:7], 'branch': '${GIT_BRANCH}', 'date': '${BUILD_DATE}'}, open('lib/version.json', 'w'))"

# Detect OS and build accordingly
OS_NAME=$(uname -s)
case "$OS_NAME" in
    Linux*)
        echo "Building for Linux..."
        
        # Install system dependencies if needed (Ubuntu/Debian)
        if command -v apt-get &> /dev/null; then
            echo "Installing system dependencies..."
            sudo apt-get update
            sudo apt-get install -y libgl1-mesa-glx libglib2.0-0
        fi
        
        pyinstaller --onefile \
          --windowed \
          --name=auto_roi_calculator_Linux \
          --add-data="doc/art/icon:doc/art/icon" \
          --hidden-import=numpy.core._multiarray_umath \
          --hidden-import=numpy._core._multiarray_umath \
          --hidden-import=dask \
          --hidden-import=dask.array \
          --hidden-import=xsdata_pydantic_basemodel \
          --collect-all aicsimageio \
          --collect-all PyQt5 \
          auto_roi_calculator.py
        ;;
        
    Darwin*)
        echo "Building for macOS..."
        pyinstaller --onefile \
          --windowed \
          --name=auto_roi_calculator_macOS \
          --add-data="doc/art/icon:doc/art/icon" \
          --hidden-import=numpy.core._multiarray_umath \
          --hidden-import=numpy._core._multiarray_umath \
          --hidden-import=dask \
          --hidden-import=dask.array \
          --hidden-import=xsdata_pydantic_basemodel \
          --collect-all aicsimageio \
          --collect-all PyQt5 \
          auto_roi_calculator.py
        ;;
        
    *)
        echo "Unknown OS: $OS_NAME"
        echo "For Windows, use build.bat instead"
        exit 1
        ;;
esac

echo ""
echo "=== Build Complete ==="
echo "Executable location: dist/"
ls -lh dist/

# ============================================
# build.bat - Windows build script
# ============================================
# @echo off
# echo === Auto ROI Calculator Build Script (Windows) ===
# 
# REM Check for Python
# where python >nul 2>nul
# if %ERRORLEVEL% NEQ 0 (
#     echo Error: Python not found
#     exit /b 1
# )
# 
# echo Using Python: 
# python --version
# 
# REM Install dependencies
# echo Installing dependencies...
# python -m pip install --upgrade pip
# python -m pip install -r requirements.txt
# python -m pip install pyinstaller
# 
# REM Create version file
# echo Creating version file...
# for /f "tokens=*" %%i in ('git rev-parse HEAD 2^>nul') do set GIT_COMMIT=%%i
# if "%GIT_COMMIT%"=="" set GIT_COMMIT=local
# for /f "tokens=*" %%i in ('git rev-parse --abbrev-ref HEAD 2^>nul') do set GIT_BRANCH=%%i
# if "%GIT_BRANCH%"=="" set GIT_BRANCH=local
# 
# python -c "import json; from datetime import datetime; json.dump({'commit': '%GIT_COMMIT%'[:7], 'branch': '%GIT_BRANCH%', 'date': datetime.utcnow().isoformat() + 'Z'}, open('lib/version.json', 'w'))"
# 
# REM Build executable
# echo Building for Windows...
# pyinstaller --onefile ^
#   --windowed ^
#   --name=auto_roi_calculator_Windows ^
#   --add-data="doc/art/icon;doc/art/icon" ^
#   --hidden-import=numpy.core._multiarray_umath ^
#   --hidden-import=numpy._core._multiarray_umath ^
#   --hidden-import=dask ^
#   --hidden-import=dask.array ^
#   --hidden-import=xsdata_pydantic_basemodel ^
#   --collect-all aicsimageio ^
#   --collect-all PyQt5 ^
#   auto_roi_calculator.py
# 
# echo.
# echo === Build Complete ===
# echo Executable location: dist\
# dir dist\