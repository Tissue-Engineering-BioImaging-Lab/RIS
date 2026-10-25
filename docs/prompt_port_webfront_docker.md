# Prompt: port the SARIS Streamlit webfront and Docker stack to another project

Paste everything below the line into the Claude agent of the target project.

***

## Role

You are a senior principal research engineer working on this repository. Follow the global instructions in `~/.claude/CLAUDE.md` and any project `CLAUDE.md` without exception. They govern code style (2 spaces, black, 80 columns, full static typing, trailing underscore on arguments, assertions at the start and end of each function, docstrings, my `Logger` module) and the writing style of all prose you produce.

## Goal

Create a Streamlit webfront for this project and a Docker stack behind it. The webfront must let a user select input images or data, set the project parameters, start processing, watch progress, view results and download them as a ZIP archive. The Docker stack must run the webfront and a headless batch core from the same source tree with reproducible builds.

This project is a sibling of SARIS (Scale-Aware Region Identification System). It shares the folder layout and the logic architecture but implements different methods. Reuse the architecture of SARIS. Do not reuse its domain logic.

## Phase 0: discovery (mandatory before writing any file)

Execute these steps and report the findings before you implement anything.

1. Map this repository. List the entry points (`gui.py`, `cli.py`, `run_batch.py`, `webapp.py` or their equivalents) and the package layout under `lib/`.
2. Identify the single function that performs the batch computation (the equivalent of `lib.processing.process_images_parallel`). Record its signature and its return shape. Record whether it accepts a progress callback and an abort callback.
3. Identify the constants module (the equivalent of `lib/constants.py`) that holds parameter names, defaults, minimum and maximum values and valid file formats. The webfront must read its widgets from these constants and must not duplicate literal values.
4. Identify the image or data discovery function (the equivalent of `lib.image_process.discover_images`) and the file loader.
5. Identify the desktop GUI parameter widget (the equivalent of `Parameters_Widget.get_parameters()`). The dictionary produced by the webfront must have the same keys and value types as this dictionary.
6. Read `pyproject.toml` `requirements.txt` `justfile` `.gitignore` and `.github/workflows/`. Record the Python version and the dependency manager (`uv`).
7. Check whether Docker and `docker compose` are available. If they are not available ask for permission before any installation.
8. List every assumption that you cannot confirm from the code. Ask me a focused question for each one instead of guessing.

## Reference architecture to reproduce

The reference implementation is the SARIS repository (`/home/contesini/x2_research/x3_SARIS`). Read these files before you design anything: `webapp.py` `run_batch.py` `lib/webapp/` `docker-compose.yml` `dockerfile/Dockerfile.core` `dockerfile/Dockerfile.webapp` `dockerfile/requirements-*.txt` `justfile` `tests/test_folder_uploader.py` `tests/test_zip_results.py`. Do not edit the SARIS repository.

### Folder layout

```
webapp.py                         Streamlit entry point (UI only)
run_batch.py                      headless CLI entry point (argparse + tqdm)
lib/webapp/__init__.py            public exports
lib/webapp/processing.py          run_processing(): thin wrapper over the core batch function
lib/webapp/zip_results.py         build_results_zip_bytes(): in-memory ZIP
lib/webapp/folder_uploader.py     folder_uploader() and save_uploaded_folder_files()
lib/webapp/frontend/folder_uploader/index.html   static Streamlit component (no JS build step)
dockerfile/Dockerfile.core
dockerfile/Dockerfile.webapp
dockerfile/requirements-core.txt
dockerfile/requirements-webapp.txt
docker-compose.yml
tests/test_folder_uploader.py
tests/test_zip_results.py
```

### Design decisions to preserve (and why)

1. **UI and logic separation.** `lib/webapp/processing.py` and `lib/webapp/zip_results.py` do not import `streamlit`. This allows unit tests without a Streamlit runtime. Only `webapp.py` and `folder_uploader.py` import `streamlit`.
2. **One core function for three front ends.** The desktop GUI, `run_batch.py` and `webapp.py` call the same batch function with the same `params` dictionary. The webfront must not fork the computation.
3. **Environment variables for paths.** `AUTO_ROI_INPUT_DIR` and `AUTO_ROI_OUTPUT_DIR` set the defaults in both entry points. Rename them with the prefix of this project. The Docker images set them to `/app/input` and `/app/output`.
4. **Three input modes:** server folder path, multi-file upload and browser folder upload. Uploaded files are staged under `<output>/_uploads/<timestamp>/`. A signature of file names and sizes prevents re-staging on each Streamlit rerun.
5. **Folder upload through a static component.** The `webkitdirectory` picker in `index.html` base64-encodes every supported file and returns `[{"relative_path": ..., "data_base64": ...}]`. `save_uploaded_folder_files` filters by extension and rejects any path that resolves outside the destination directory (path traversal guard). Keep this guard and keep its test.
6. **Output folder is always a server path.** State this in the widget label.
7. **Run output tracking by modification time.** Output file names are deterministic so a re-run overwrites existing files. Compare `st_mtime` before and after the run. Existence checks alone are not sufficient. Verify whether the same condition holds in this project.
8. **Progress callback contract:** `callback(completed_count_, item_, status_, error_msg_)`. Errors are collected and shown without stopping the batch. The return value is `{"processed": int, "errors": [(path, message)], "aborted": bool}`. Adapt this only if the core function of this project differs and document the difference.
9. **Session state** holds the last result and the ZIP bytes so that Streamlit reruns do not discard them. The ZIP is built in memory and served with `st.download_button`. The output volume is never exposed to the browser.
10. **Two images from one tree.** `saris-core` runs `run_batch.py` as entrypoint. `saris-webapp` runs `streamlit run webapp.py --server.address=0.0.0.0 --server.port=8501`. Both use `python:<project version>-slim` with `libgl1` and `libglib2.0-0`. Both copy only what they need (`lib/` plus the entry point plus assets). Both declare `VOLUME` for input and output.
11. **Compose file.** The `webapp` service publishes `8501`. The `core` service sits behind the `batch` profile. Both mount `./input` and `./output`. Use project-specific image names.
12. **`justfile` recipes.** Add or adapt `start-web` `docker-build-webapp` `docker-build-core` `docker-build-all` `docker-run-webapp` `docker-run-core` `deploy` `undeploy`. Follow the template in `~/.claude/CLAUDE.md` for style.
13. **Logging.** Use the `Logger` module. Log the user action `Processing start` with the number of items the output path and the parameters. Call `Logger.flush_all()` after errors.

### Known defects in SARIS that you must not copy

Verify each item in SARIS and report whether you confirmed it.

1. `dockerfile/requirements-webapp.txt` appears to be a full freeze of the development environment. It lists `napari` `torch` CUDA packages `gurobipy` `ipykernel` and other packages that the webfront may not import. Build the requirements of this project from the actual imports of the code reachable from `webapp.py` and `run_batch.py`. Pin exact versions. Document how you derived the list.
2. The `justfile` recipes `build-docker-image` and `run-docker-image` reference `Dockerfile.linux` and `{{main_bin}}`. These can be stale. Do not copy them.
3. The images run as root. Add a non-root user unless this conflicts with volume permissions. If it conflicts document the trade-off.
4. No `HEALTHCHECK` is defined. Add one for the webapp (`/_stcore/health` is the Streamlit health endpoint. Confirm it against the Streamlit version that you pin).
5. Check whether a `.dockerignore` exists. Create one that excludes `.venv` `.git` `var` `output` `results` `docs/build` and `__pycache__`.
6. Uploads are written inside the output folder. Evaluate whether a separate staging directory is preferable and state your decision with the reason.
7. Verify that model weights or other downloaded assets (if this project uses any) are not fetched at container start without a persistent cache volume.

## Project-specific adaptation

- Build the parameter section of `webapp.py` from this project's constants. Each parameter gets the widget that matches its type (`st.radio` for enumerations `st.selectbox` for lists `st.slider` for bounded floats `st.number_input` for bounded integers).
- Reproduce the parameter dictionary of the desktop GUI exactly.
- Display every produced image in the results section. Add other result types (tables or JSON or PDF) only if this project produces them.
- Replace the title the caption the logo and the contact links with the values of this project. Ask me for any value that you cannot find in the repository.
- Respect the Data Visualisation rules of `~/.claude/CLAUDE.md` for any chart that you add.

## Constraints

1. Do not modify the core computation modules. If a change is unavoidable explain it first and wait for my approval.
2. Do not run `docker build` or `docker compose up` before I confirm. Provide the commands and the expected output.
3. Do not push. Use Conventional Commits with the types of `~/.claude/CLAUDE.md` and one commit per logical unit (for example `feat(webapp)` `build(docker)` `test(webapp)` `chore(justfile)`).
4. Before the code give the full environment specification: Python version `requirements` files `Dockerfile` files and `docker-compose.yml`.
5. Work in steps and use a divide and conquer sequence: (a) `lib/webapp` helpers with tests (b) `run_batch.py` (c) `webapp.py` (d) requirements and Dockerfiles (e) compose and `justfile` (f) documentation. Stop after each step and report what was verified.

## Testing requirements

- pytest tests for every new function with `pytest.mark.parametrize` where parameters vary.
- Mirror `tests/test_folder_uploader.py` (extension filter nested folders path traversal rejection base64 round trip) and `tests/test_zip_results.py` (empty input subfolder structure preserved).
- Add a test of `run_processing` with a stub batch function that checks directory creation and callback forwarding.
- Run `uv run pytest --cov=lib/webapp` and report the coverage. The target is 100% of new code.
- Run the Streamlit app locally with `uv run streamlit run webapp.py` and verify the five sections with a small sample before containerisation. Use the `/browse` skill for any browser interaction.
- After my confirmation build both images and verify: the webapp responds on `http://localhost:8501` the health endpoint returns success the core image processes `./input` into `./output` and the exit code is non-zero when an item fails.

## Deliverables

1. All files of the layout above adapted to this project.
2. Updated `README.md` section with usage of the webfront and the Docker commands.
3. `ai_agent_report.md` in the repository root using the structure defined in `~/.claude/CLAUDE.md`. List under **"new innovative insights"** every improvement over SARIS with its reference. Mark each statement as verified fact or assumption or recommendation. Write "I don't know" for anything that you cannot confirm.

## Definition of done

- Phase 0 findings were reported and my open questions were answered.
- Tests pass and the coverage of new code is reported.
- The webapp ran locally with a real sample.
- Both Docker images build and the commands in the README reproduce the run (only after my confirmation to build).
- The report lists every deviation from the SARIS architecture and the reason for each.
