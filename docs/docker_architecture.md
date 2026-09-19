# Docker Architecture — SARIS

This document describes how SARIS is packaged into Docker images and how
those images are wired together for deployment. It is written so the
pattern can be lifted into another project: two purpose-built images
sharing one library, orchestrated by Compose, with `just` recipes as the
human-facing entry point.

## 1. Design principle: one core library, two thin entrypoints

The computation lives entirely in `lib/` and is import-agnostic — it has
no knowledge of which frontend calls it. Two Docker images wrap that same
`lib/` with a different entrypoint script and a different dependency set:

| Image           | Entrypoint script | Purpose                                   | Exposed port |
|------------------|--------------------|--------------------------------------------|--------------|
| `saris-core`     | `run_batch.py`     | Headless batch CLI (HPC / CI / cron jobs)   | none         |
| `saris-webapp`   | `webapp.py`        | Interactive browser UI (Streamlit)          | `8501`       |

Both entrypoint scripts call the exact same orchestration function,
`lib.processing.process_images_parallel`, so a result produced through the
web UI is byte-for-byte identical to one produced by the batch CLI. Only
the shell around that call differs: `run_batch.py` drives a `tqdm`
progress bar and reads CLI flags; `webapp.py` drives a Streamlit progress
bar and reads widget state. The desktop PyQt6 GUI (`gui.py`, not
containerized) is a third frontend over the same function.

**Why this matters when porting the pattern**: keep every image's
`Dockerfile` a *thin shell* — dependency install + copy `lib/` + copy one
entrypoint file. Never let business logic live inside an entrypoint
script; if it does, the two images silently diverge over time.

## 2. Image definitions

Both Dockerfiles live under `dockerfile/` (not the repo root) to keep
build context organized as the number of images grows. Both are built
from the **repository root** as build context (`context: .` in Compose),
so they can `COPY lib/ ./lib/` regardless of their own location.

### 2.1 `dockerfile/Dockerfile.core` (headless / batch)

```dockerfile
FROM python:3.14-slim
WORKDIR /app
RUN apt-get update && apt-get install -y libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*
COPY dockerfile/requirements-core.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY lib/ ./lib/
COPY run_batch.py .
RUN mkdir -p /app/input /app/output /app/var/log
VOLUME ["/app/input", "/app/output"]
ENV AUTO_ROI_INPUT_DIR=/app/input AUTO_ROI_OUTPUT_DIR=/app/output
ENTRYPOINT ["python", "run_batch.py"]
```

Key points:
- `libgl1` / `libglib2.0-0` are installed because `opencv`/`scikit-image`
  image codecs pull in shared libraries expected by a desktop OpenGL
  stack, even in a headless container.
- No `EXPOSE`, no server process — the container runs once, processes
  `/app/input` into `/app/output`, and exits with the process's exit code
  (non-zero on any image failure — see `run_batch.py`'s `SystemExit(1)`).
  This makes it composable with cron, CI, or an HPC job scheduler.
- Configuration is env-var first (`AUTO_ROI_INPUT_DIR`,
  `AUTO_ROI_OUTPUT_DIR`), with CLI flags (`--criteria`, `--window-scale`,
  etc.) layered on top for per-run overrides — see `docker-run-core` in
  the justfile, which forwards `{{args}}` straight to the entrypoint.

### 2.2 `dockerfile/Dockerfile.webapp` (interactive)

```dockerfile
FROM python:3.14-slim
WORKDIR /app
RUN apt-get update && apt-get install -y libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*
COPY dockerfile/requirements-webapp.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY lib/ ./lib/
COPY webapp.py .
COPY docs/art ./docs/art
RUN mkdir -p /app/input /app/output /app/var/log
VOLUME ["/app/input", "/app/output"]
ENV AUTO_ROI_INPUT_DIR=/app/input AUTO_ROI_OUTPUT_DIR=/app/output
EXPOSE 8501
ENTRYPOINT ["streamlit", "run", "webapp.py", "--server.address=0.0.0.0", "--server.port=8501"]
```

Differences from the core image:
- Extra `pip` package: `streamlit` (see §2.3).
- Extra `COPY docs/art` — the webapp renders a lab logo
  (`docs/art/label/teb_label_auto-roi-saris.png`) from a path resolved
  relative to `webapp.py`'s own directory, so the asset must exist inside
  the image at the same relative location as in the source tree.
- `--server.address=0.0.0.0` is required — Streamlit binds to `localhost`
  by default, which is unreachable from outside the container.
- Uses `EXPOSE 8501` (Streamlit's default port) and stays alive as a long
  running server process, unlike the core image.

### 2.3 Dependency files: two lockfiles, one line of difference

`dockerfile/requirements-core.txt` and `dockerfile/requirements-webapp.txt`
are near-identical pinned dependency snapshots; the only substantive
difference is that the webapp variant adds `streamlit==<version>`. They
are generated from the single `pyproject.toml` / `uv.lock` at the repo
root (via `uv export` or equivalent), then split so the batch image never
pulls in a browser-facing framework it doesn't need. This keeps the core
image's attack surface and build time smaller for HPC/CI use.

**Porting note**: if a future project's frontend/backend dependency sets
diverge more (e.g. a heavier ML dependency only used by the backend), the
same split-requirements-file pattern still applies — one requirements
file per image, both derived from one source of truth.

## 3. Orchestration: `docker-compose.yml`

```yaml
services:
  webapp:
    build:
      context: .
      dockerfile: dockerfile/Dockerfile.webapp
    image: saris-webapp:latest
    ports:
      - "8501:8501"
    volumes:
      - ./input:/app/input
      - ./output:/app/output

  core:
    build:
      context: .
      dockerfile: dockerfile/Dockerfile.core
    image: saris-core:latest
    volumes:
      - ./input:/app/input
      - ./output:/app/output
    profiles:
      - batch
```

Design choices worth carrying forward:

- **Shared bind mounts, not a shared volume.** Both services mount the
  *same host directories* (`./input`, `./output`) rather than a Docker
  named volume. This lets a human (or another process) drop files into
  `./input` from the host, run either container against them, and read
  results back from `./output` without needing `docker cp` or a shared
  network volume. It also means `webapp` and `core` never need to talk to
  each other directly — the filesystem is the integration point.
- **`profiles: [batch]` on `core`.** Compose profiles gate which services
  start on a bare `docker compose up`. Because `core` is a one-shot batch
  job (not a server), it must not be started implicitly alongside the
  always-on `webapp` service. `docker compose up` starts only `webapp`;
  running the batch job requires an explicit
  `docker compose --profile batch up core` (or, in this repo, the `just
  docker-run-core` recipe, which uses a plain `docker run` instead of
  Compose so it can pass one-off CLI args cleanly).
- **`image:` pins a stable tag.** Naming the built image explicitly
  (`saris-webapp:latest`, `saris-core:latest`) rather than letting Compose
  derive a project-prefixed name keeps the `just docker-run-*` recipes
  (which invoke `docker run` directly, bypassing Compose) referencing the
  same image Compose built.

## 4. Human-facing entry point: the `justfile`

The `justfile` is the single place documenting every Docker-related
command, so nobody needs to memorize raw `docker build`/`run`/`compose`
invocations. The relevant recipes:

```justfile
docker-build-all: docker-build-webapp docker-build-core

docker-build-webapp:
  docker build -f dockerfile/Dockerfile.webapp -t saris-webapp:latest .

docker-build-core:
  docker build -f dockerfile/Dockerfile.core -t saris-core:latest .

docker-run-webapp:
  docker run --rm -p 8501:8501 \
    -v $(pwd)/input:/app/input -v $(pwd)/output:/app/output \
    saris-webapp:latest

docker-run-core *args:
  docker run --rm \
    -v $(pwd)/input:/app/input -v $(pwd)/output:/app/output \
    saris-core:latest {{args}}

deploy: docker-build-all
  docker compose up -d webapp

undeploy:
  docker compose down
```

Notes:
- `docker-run-core *args` uses `just`'s variadic-args syntax so that
  `just docker-run-core -- --criteria signal-entropy --window-scale 0.4`
  forwards flags straight through to `run_batch.py`'s `argparse` parser
  inside the container — one-off parameter overrides without editing any
  file.
- `deploy` always rebuilds both images before bringing the webapp up
  (`docker-build-all` as a just dependency), so a stale image is never
  silently deployed.
- `just start-web` (native, no Docker) and `docker-run-webapp` /
  `deploy` (containerized) are deliberately kept as separate recipes so
  local development never requires Docker, while deployment always goes
  through it.

## 5. Data flow summary

```
Host ./input/  ──(bind mount)──► /app/input  ──┐
                                                 │  process_images_parallel()
Host ./output/ ◄──(bind mount)──► /app/output ◄─┘

   webapp container: Streamlit UI reads/writes the same /app/input,/app/output
   core container:   run_batch.py reads/writes the same /app/input,/app/output
```

Both containers are stateless with respect to each other — all shared
state is the host filesystem via bind mounts. This is what allows the
`webapp` service to run indefinitely while `core` runs on demand, without
any inter-container networking, message queue, or shared database.

## 6. Checklist for porting this pattern to another project

1. Split requirements into `requirements-<flavor>.txt` files, one per
   image, all derived from a single lockfile / `pyproject.toml`.
2. Keep every `Dockerfile` a thin shell: install deps → `COPY` shared
   library code → `COPY` one entrypoint file. No business logic inline.
3. Route all images through the *same* orchestration function so
   frontends can never numerically diverge.
4. Use bind-mounted host directories (not named volumes) when a human
   needs to drop files in / pull results out directly.
5. Gate one-shot/batch services behind a Compose `profiles:` entry so
   `docker compose up` only starts the always-on service(s).
6. Mirror every `docker build`/`run`/`compose` invocation as a `just` (or
   `make`) recipe so the raw commands never need to be memorized or
   copy-pasted from documentation.
