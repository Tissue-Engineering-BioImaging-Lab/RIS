I'll convert this GitHub Actions workflow into a Windows Dockerfile that builds your application locally.

Windows Dockerfile for ROI Calculator

Code 

\# escape=` FROM mcr.microsoft.com/windows/servercore:ltsc2022 # Set working directory WORKDIR C:\app # Install Chocolatey RUN powershell -NoProfile -ExecutionPolicy Bypass -Command `    "Set-ExecutionPolicy Bypass -Scope Process -Force; `    [Sys

I've created a Windows Dockerfile that replicates your GitHub Actions workflow. Here's how to use it:

## Building and Running

**Build the Docker image:**

bash

```bash
docker build -t auto-roi-builder .
```

**Run the container and extract the executable:**

bash

```bash
# Run the container
docker run --name roi-build auto-roi-builder

# Copy the built executable from the container to your local machine
docker cp roi-build:C:\app\dist\auto_roi_calculator_Windows.exe .

# Clean up the container
docker rm roi-build
```

## Key Differences from Linux Dockerfiles

1. **Escape character**: Uses ``` instead of `\` for line continuation in Windows
2. **Base image**: Uses Windows Server Core (ltsc2022)
3. **Package manager**: Uses Chocolatey to install Python
4. **Path syntax**: Windows paths (C:) instead of Unix paths
5. **Command syntax**: PowerShell/CMD commands instead of bash

## Alternative: One-liner Build Script

Create a `build.bat` file:

batch

```batch
@echo off
docker build -t auto-roi-builder . && ^
docker run --name roi-build auto-roi-builder && ^
docker cp roi-build:C:\app\dist\auto_roi_calculator_Windows.exe . && ^
docker rm roi-build && ^
echo Executable built successfully: auto_roi_calculator_Windows.exe
```

**Note**: Windows containers require Windows 10/11 Pro/Enterprise with Hyper-V or Windows Server. Make sure Docker Desktop is set to "Windows containers" mode (not Linux containers).
