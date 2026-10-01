FROM python:3.14-slim

WORKDIR /app

COPY requirements.txt .
COPY lib/ ./lib/
COPY gui.py .
COPY ./doc/art/icon ./doc/art/icon

RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    binutils \
    && rm -rf /var/lib/apt/lists/*

RUN python -m pip install --upgrade pip && \
    pip install -r requirements.txt && \
    pip install pyinstaller

RUN pyinstaller \
    --onefile \
    --windowed \
    --name=auto-roi_Linux \
    --add-data="doc/art/icon:doc/art/icon" \
    --hidden-import=numpy.core._multiarray_umath \
    --hidden-import=numpy._core._multiarray_umath \
    --hidden-import=dask \
    --hidden-import=dask.array \
    --hidden-import=xsdata_pydantic_basemodel \
    --collect-all aicsimageio \
    --collect-all PyQt5 \
    gui.py

CMD ["cp", "-r", "/app/dist/.", "/build/"]