I'll create a Dockerfile that builds your software in a Linux environment, mimicking what the GitHub Actions workflow does.

Dockerfile for Building Auto ROI Calculator

Code 

FROM python:3.12-slim-bookworm # Set working directory WORKDIR /app # Install system dependencies RUN apt-get update && apt-get install -y \    libgl1-mesa-glx \    libglib2.0-0 \    libxcb-xinerama0 \    libxcb-icccm4 \    libxcb-image0 \   

I've created a Dockerfile that builds your Auto ROI Calculator software for Linux. Here's how to use it:

## Building the Docker image:

bash

```bash
docker build \
  --build-arg GIT_COMMIT=$(git rev-parse --short HEAD) \
  --build-arg GIT_BRANCH=$(git rev-parse --abbrev-ref HEAD) \
  --build-arg BUILD_DATE=$(date -u +"%Y-%m-%dT%H:%M:%SZ") \
  -t auto-roi-calculator-builder .
```

## Running the build and extracting the executable:

bash

```bash
# Create output directory
mkdir -p build-output

# Run the container and copy the built executable
docker run --rm -v $(pwd)/build-output:/build-output auto-roi-calculator-builder
```

The executable will be in `build-output/auto_roi_calculator_Linux`.

## Key features:

- **Based on Python 3.12** (matching your workflow)
- **Includes all system dependencies** needed for PyQt5 and OpenGL
- **Creates version.json** with build metadata
- **Runs PyInstaller** with the same configuration as your GitHub Actions
- **Outputs to a mounted volume** for easy extraction

## Alternative: Interactive mode

If you want to debug or explore:

bash

```bash
docker run --rm -it auto-roi-calculator-builder /bin/bash
```

The Dockerfile closely mirrors your GitHub Actions workflow to ensure consistent builds across environments.
