# Streamlit Frontend Design — SARIS Webfront

This document describes how the SARIS Streamlit webfront (`webapp.py` +
`lib/webapp/`) is structured, so the pattern can be re-implemented in
another project. It covers the page layout, state management, the
three input-acquisition strategies (including a custom JS component for
folder uploads — something Streamlit does not support natively), and how
results are packaged for download.

## 1. Goals that shaped the design

- **Reuse the exact same computation as the desktop GUI and the batch
  CLI.** `webapp.py` contains zero image-processing logic — it only
  collects parameters, calls a shared library function, and renders
  results.
- **Run identically local or containerized.** Server-side paths default
  to environment variables (`AUTO_ROI_INPUT_DIR`, `AUTO_ROI_OUTPUT_DIR`)
  so the same script behaves correctly whether launched with `streamlit
  run webapp.py` on a workstation or inside the `saris-webapp` Docker
  image where those variables point at bind-mounted volumes.
- **Support three distinct ways of getting images in**, because a
  Streamlit app can be used both by someone with direct filesystem access
  to the server (HPC/lab workstation) and by someone with only a browser
  (remote deployment).
- **Keep Streamlit-free code testable.** Any function that doesn't need
  Streamlit's runtime (`run_processing`, `build_results_zip_bytes`,
  `save_uploaded_folder_files`) lives outside `webapp.py` in
  `lib/webapp/`, with no `import streamlit` at the top — so it can be
  unit-tested with plain pytest, no Streamlit test harness needed.

## 2. File layout

```
webapp.py                                   # the Streamlit page (top to bottom = UI order)
lib/webapp/
├── __init__.py                             # re-exports the public API
├── processing.py         → run_processing              (Streamlit-free)
├── zip_results.py        → build_results_zip_bytes      (Streamlit-free)
├── folder_uploader.py    → folder_uploader,
│                            save_uploaded_folder_files  (thin wrapper)
└── frontend/
    └── folder_uploader/
        └── index.html                       # static custom component
```

`webapp.py` is a single linear script — Streamlit's execution model reruns
the whole file top-to-bottom on every interaction, so the file is
organized as a sequence of numbered UI sections (`"1. Select Images"`,
`"2. Select Output Folder"`, …) rather than as functions/classes. This
mirrors how the rendered page reads, which is the idiomatic way to
structure a non-trivial single-page Streamlit app.

## 3. Page skeleton

```python
st.set_page_config( page_title="Auto-ROI Generator", page_icon="🔬", layout="centered" )
st.image( TEB_LOGO_LABEL )      # optional branding, guarded by .exists()
st.title( "Auto-ROI Generator" )
st.caption( "Scale-Aware Region Identification System (SARIS) — webfront" )

with st.sidebar:
    # contact / bug-report / info expanders, pointer to the desktop app
```

- `layout="centered"` (rather than `"wide"`) was chosen because the form
  is a linear wizard, not a dashboard — wide layout would leave large
  unused margins.
- Branding image load is guarded by `Path.exists()` so the app still
  boots if the asset is missing (e.g. a stripped-down deployment image),
  rather than raising on `st.image`.
- The sidebar is used exclusively for *static, non-workflow* content
  (contact info, bug reports, a pointer to the alternate desktop GUI) —
  it never holds a form input. This keeps the single top-to-bottom main
  panel the only place a user needs to look to drive a run.

## 4. Session state

Streamlit reruns the entire script on every widget interaction, so
anything that must survive a rerun (results of a long-running
computation, staged file uploads) is stored in `st.session_state`, seeded
once with an `if key not in st.session_state:` guard:

```python
run_result          # dict returned by process_images_parallel, or None
run_output_files    # list[Path] produced by the current run
run_zip_bytes       # bytes, in-memory zip of run_output_files
run_zip_filename    # str, timestamped download filename
staged_signature    # identity fingerprint of the currently staged uploads
staged_image_list   # list[str] absolute paths of staged/uploaded images
```

Two state variables (`staged_signature`, `staged_image_list`) exist
specifically to solve a Streamlit-specific problem described in §5.2.

## 5. Input acquisition — three modes behind one radio button

```python
input_mode = st.radio(
    "Input source",
    ( "Server Folder Path", "Upload Files", "Upload Folder" ),
    horizontal = True,
)
```

All three modes converge on the same downstream contract: a flat
`image_list` of absolute file paths that
`lib.processing.process_images_parallel` can open directly. This is the
key integration point to preserve when porting: whatever the UI-level
input mechanism, normalize down to "a list of paths on the same
filesystem the worker processes will read from."

### 5.1 "Server Folder Path"

For users who already have data on the machine running the container
(HPC, lab workstation with a mounted network share). A single
`st.text_input` plus `discover_images()` (a plain `lib/` filesystem
walker, no Streamlit dependency) lists matching files directly — no
upload, no copy, zero duplication of potentially large microscopy files.

### 5.2 "Upload Files" — browser file picker, with dedup against reruns

```python
uploaded_files = st.file_uploader( ..., accept_multiple_files=True )

if uploaded_files:
    signature = tuple( ( f.name, f.size ) for f in uploaded_files )
    if signature != st.session_state.staged_signature:
        # copy each UploadedFile to disk under output/_uploads/<timestamp>/
        ...
        st.session_state.staged_signature = signature
        st.session_state.staged_image_list = staged_image_list
    image_list = st.session_state.staged_image_list
```

**Why the signature check exists**: every widget interaction anywhere on
the page (e.g. moving the window-scale slider) triggers a full script
rerun. Without the `signature != staged_signature` guard, each rerun
would re-copy the same uploaded files to a *new* timestamped directory,
leaking duplicate copies onto disk on every parameter tweak. The
signature — a cheap tuple of `(filename, size)` — is the identity check
that makes the copy idempotent across reruns for the same upload.
`st.file_uploader`'s in-memory `UploadedFile` objects are streamed to
disk with `shutil.copyfileobj` rather than read fully into memory, so
this scales to large microscopy files.

### 5.3 "Upload Folder" — a custom static Streamlit component

Streamlit's built-in `st.file_uploader` has **no folder-picker mode** —
the browser's native folder picker requires the non-standard
`webkitdirectory` HTML attribute, which Streamlit does not expose. This
project implements a minimal **static custom component** to add it,
without pulling in a JS build toolchain (no React, no npm build step —
just one static `index.html`).

**How a static custom component works:**

```python
# lib/webapp/folder_uploader.py
_folder_uploader_component = components.declare_component(
    "folder_uploader",
    path = str( FRONTEND_DIR ),   # a directory containing index.html
)

def folder_uploader( key_=None ):
    return _folder_uploader_component(
        valid_extensions = list( File_Constants.VALID_IMAGE_FORMATS ),
        key = key_,
        default = None,
    )
```

`components.declare_component(name, path=...)` (as opposed to `url=...`,
used for a dev server during component *development*) tells Streamlit to
serve the given directory's `index.html` inside a sandboxed `<iframe>`.
No `package.json`, no bundler, no external component library — this is
the lightest-weight way to add custom browser behavior to a Streamlit
app when the interaction is simple enough to hand-write in vanilla JS.

**The component's JS (`lib/webapp/frontend/folder_uploader/index.html`)
implements the Streamlit component wire protocol by hand**, via
`window.parent.postMessage`:

| Message type                     | When sent                                             |
|-----------------------------------|--------------------------------------------------------|
| `streamlit:componentReady`        | once, on load — tells Streamlit the iframe can receive `render` events |
| `streamlit:setFrameHeight`        | after layout changes — keeps the iframe sized to content, no scrollbars |
| `streamlit:setComponentValue`     | after the user picks a folder — this becomes `folder_uploader()`'s Python return value |

The component listens for the folder input's `change` event, filters
files by extension client-side (`valid_extensions`, passed in from
Python as a component arg so the *same* `File_Constants` list drives both
the Python-side and JS-side allowlists), reads every valid file as
base64 via `FileReader.readAsDataURL`, and posts the whole batch back as
one `setComponentValue` call:

```js
{ relative_path: file.webkitRelativePath, data_base64: "..." }
```

**Back on the Python side**, `save_uploaded_folder_files()` decodes and
writes these to disk, preserving the picked folder's subfolder structure
and defending against path traversal:

```python
destination_path = ( destination_dir / relative_path ).resolve()
if destination_dir not in destination_path.parents:
    continue   # relative_path tried to escape destination_dir — skip it
```

This path-traversal guard matters because `relative_path` originates from
browser-supplied, not server-trusted, input (`webkitRelativePath`) — a
crafted value like `../../etc/passwd` must not be able to write outside
the intended upload directory.

The same staged-signature dedup pattern from §5.2 is reused here (keyed
on `(relative_path, len(data_base64))` instead of `(name, size)`) so
slider tweaks don't re-decode and re-write the same folder repeatedly.

**Porting note**: this static-component pattern (`declare_component(...,
path=...)` + hand-rolled `postMessage` protocol, no npm/React) is
reusable any time a Streamlit app needs one small piece of native browser
behavior Streamlit doesn't expose — file-system-access APIs, drag-and-
drop zones with custom validation, clipboard access, etc. Reach for the
full `streamlit-component-lib` npm package only if the component needs
real interactivity/state beyond "collect something in the browser, hand
it to Python once."

## 6. Parameters form

```python
imaging_mode = st.radio( "Imaging Mode", tuple( m.value for m in Image_Modes ), horizontal=True )

col_left, col_right = st.columns( 2 )
with col_left:
    criteria = st.selectbox( "Criteria", Parameter_Constants.CRITERIA_OPTIONS )
    window_scale = st.slider( "Window Scale", min_value=..., max_value=..., value=..., step=... )
with col_right:
    rank = st.selectbox( "Rank", Parameter_Constants.RANK_OPTIONS )
    number_samples = st.number_input( "Number of Samples", min_value=..., max_value=..., value=... )
```

Every option list and numeric bound is imported from
`lib.constants.Parameter_Constants` / `Image_Modes` — the same enums and
constants class consumed by the desktop PyQt6 GUI and the batch CLI's
`argparse` `choices=`. No parameter option is hardcoded twice; adding a
new `criteria` value requires editing exactly one file
(`lib/constants.py`) to update all three frontends at once.

The assembled `params` dict is intentionally shaped to match what
`process_images_parallel` (and, by extension, every frontend) expects:

```python
params = {
    "criteria": criteria,
    "window_scale": window_scale,
    "number_samples": int( number_samples ),
    "rank": rank,
    "imaging_mode": imaging_mode,
}
```

## 7. Run execution and progress reporting

```python
start_disabled = not image_list or not output_folder
if st.button( "Start", type="primary", disabled=start_disabled ):
    progress_bar = st.progress( 0.0, text="Starting..." )
    status_text = st.empty()
    warnings_container = st.container()

    def on_progress( completed_count_, image_file_, status_, error_msg_ ):
        progress_bar.progress( completed_count_ / total_images, text=f"..." )
        status_text.text( f"Last processed: ..." )
        if status_ == "error":
            warnings_container.warning( f"Failed to process ...: {error_msg_}" )

    result = run_processing( image_list, params, output_folder, progress_callback_=on_progress )
```

- The **Start button is disabled** (`disabled=start_disabled`) rather
  than validated after the click — this is a general Streamlit pattern
  for preventing invalid submissions without needing an error banner.
- `run_processing` (Streamlit-free) forwards `progress_callback_` straight
  into `process_images_parallel`, which calls it synchronously after each
  worker future completes. Because Streamlit's `st.progress`/`st.empty`
  placeholders can be updated from within the *same* script run (no
  threading/websocket plumbing needed — the whole run happens inside one
  button-click script execution), this gives live progress purely via a
  plain callback, no polling or session-state ping-pong required.
- `st.empty()` and `st.container()` are pre-created *before* the loop
  starts specifically so later calls to `.text()` / `.warning()` update
  those same placeholders in place, instead of each callback invocation
  appending a new element to the page.

### 7.1 Detecting which files a run actually produced

Because output filenames are deterministic (derived from input name +
criteria + window scale, no run ID), re-running over the same inputs
overwrites files at the same paths. To still correctly report "what did
*this* run produce" (for the results gallery and the zip download), the
script snapshots every output file's mtime before the run and diffs
against it after:

```python
mtimes_before_run = { p: p.stat().st_mtime for p in output_path.rglob("*") if p.is_file() }
...
st.session_state.run_output_files = sorted(
    p for p in output_path.rglob("*")
    if p.is_file() and mtimes_before_run.get(p) != p.stat().st_mtime
)
```

This is a reusable trick for any pipeline with deterministic, potentially
overwritten output paths: existence-diffing alone would silently miss an
overwritten file; mtime-diffing catches it.

## 8. Results panel

```python
if result is not None:
    st.success( f"Finished: {success_count} / {result['processed']} ..." )
    # expander listing (image_file, error_msg) for result["errors"]
    if st.session_state.run_zip_bytes:
        st.download_button( "⬇️ Download Results (.zip)", data=..., file_name=..., mime="application/zip" )
    for png_path in new_pngs:
        st.image( str(png_path), caption=png_path.name )   # inline preview
    with st.expander(...):   # flat list of this run's output files
    with st.expander(...):   # full recursive browse of the output folder
```

- **Zip built in memory** (`build_results_zip_bytes`, pure `zipfile` +
  `BytesIO`, no temp file on disk) and handed to `st.download_button` as
  `bytes` — this avoids exposing the server's output filesystem to the
  browser via a static file route, which Streamlit doesn't provide
  anyway. It also means the zip is rebuilt only once per run (stored in
  `session_state.run_zip_bytes`), not regenerated on every rerun the
  download button's presence might otherwise trigger.
- Result **images are rendered inline** via `st.image` directly from
  their on-disk path — no need to read bytes into memory first, Streamlit
  accepts a path string directly.
- Two separate expanders exist for "this run's files" vs. "everything in
  the output folder" because the output folder is a persistent,
  shared-across-runs directory (especially in the Docker deployment,
  where it's a bind-mounted host folder) — users need both "what did I
  just make" and "what's accumulated there over time."

## 9. Logging

```python
Logger.configure( name_="webapp", level_=20 )
log = Logger.get_logger()
...
log.info( f"USER: Processing start. Input: {len(image_list)} images. ..." )
Logger.flush_all()
```

The webapp uses the same project-wide `Logger` module as the desktop GUI
and batch CLI (not Python's bare `logging`), so all three frontends'
activity lands in the same structured log format/sink. `Logger.flush_all()`
is called immediately after each log statement rather than relying on
buffered/lazy flush — important in a request/response-style rerun model
where the process doesn't idle long enough to guarantee a background
flush before the next interaction.

## 10. Checklist for porting this pattern to another project

1. Keep the Streamlit script a thin, linear presentation layer; put every
   testable piece of logic in a sibling package with no `import
   streamlit`, so it's unit-testable without a Streamlit runtime.
2. Import all dropdown options / numeric bounds from one shared constants
   module also used by any other frontend (CLI, desktop GUI) — never
   duplicate an options list.
3. Guard any file-system side effect that runs inside the main script
   body (uploads, copies) with a `session_state` identity/signature check
   — Streamlit reruns the whole script on unrelated widget interactions.
4. For progress reporting during a long-running call inside a button
   handler, pre-create placeholders (`st.progress`, `st.empty`,
   `st.container`) and pass a plain synchronous callback into the
   worker — no threads or polling needed within one script run.
5. When a UI need falls outside Streamlit's native widgets (a folder
   picker, drag-and-drop with custom rules, etc.), reach first for a
   static custom component (`components.declare_component(path=...)` +
   hand-written `postMessage` protocol) before pulling in a full
   React/npm component toolchain.
6. Build downloadable artifacts (zips, reports) in memory and serve them
   via `st.download_button(data=bytes)` rather than writing a temp file
   and trying to expose it as a URL.
7. If output paths are deterministic and can be overwritten by a rerun,
   diff by mtime (not just existence) to know what a given run actually
   touched.
