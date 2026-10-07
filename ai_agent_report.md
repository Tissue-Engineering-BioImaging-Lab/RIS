# AI Agent Report: SARIS-AI-mode Integration

**Date:** 2026-10-04
**Agent:** Scientific Image Processing Assistant

## Explanation of what the agent did

### User's original prompt

A co-worker built a standalone research project, `SARIS-SAM/`, that replaces SARIS's
sliding-window ROI search with a segmentation-guided approach (using `micro-sam`, a
microscopy-finetuned SAM model) and benchmarked it against SARIS's existing pipeline. The task
was to fold this into the main SARIS project as a second, user-selectable mode:

1. Understand what `SARIS-SAM/` does.
2. Introduce two modes: **saris-classic** (existing sliding-window search) and
   **saris-ai-mode** (new segmentation-guided search).
3. Do not include the `SARIS-SAM/` folder itself in the project; port the AI-mode logic into
   `lib/` as a new module.
4. Guarantee saris-ai-mode returns the exact number of ROIs the user requested.
5. Bring the required supporting changes into the main project to make saris-ai-mode
   operational.
6. Update `requirements`/`pyproject.toml`.
7. Expose the mode as a facade-level toggle: a CLI argument, and a GUI/webapp toggle
   (same pattern as the existing Imaging Mode toggle).
8. Write and run a real performance/score comparison test between the two modes.

### Reasoning of the AI agent

`SARIS-SAM/` was read in full (its `CLAUDE.md` plan log and `doc.md` mechanism explainer) to
understand its architecture: segmentation → per-instance centroid → fixed-size window centered
on the centroid → the *same* noise filter, scoring criteria, non-overlap de-duplication, and
output pipeline SARIS-classic already uses, imported unmodified. Its own benchmarking
(`CLAUDE.md` §9) honestly documented that segmentation-guided candidate counts are bounded by
segment count, not `number_samples` — i.e. AI-mode as originally built does **not** reliably
return the requested ROI count, which is exactly requirement #4 above.

The main project was then explored directly (not re-using `SARIS-SAM/`'s stale copy of
`SARIS-main`): `lib/auto_roi/calculate_auto_roi.py` (the classic engine), the shared
`lib/processing/process_image_worker.py` choke point used identically by the desktop GUI,
Streamlit webapp, and headless batch CLI (`run_batch.py`), and the existing toggle pattern
(`Imaging_Mode_Widget` in `lib/gui/widgets.py`).

### Proposed logic for the solution of the prompt

- Extract the two pieces of logic `SARIS-SAM` needed to share with classic mode
  (`get_criteria_function`, `is_window_above_noise_floor`) into `lib/auto_roi/`, behavior-
  preserving for classic mode.
- Port `SARIS-SAM`'s segmentation pipeline into `lib/ai_mode/`, calling directly into
  `lib.auto_roi` (no sys.path bridge needed — it's the same package now).
- Add a hybrid grid top-up (`fill_remaining_rois.py`) so AI-mode fills any shortfall from the
  classic sliding-window grid — and, where that still falls short because a segmentation
  pick's own exclusion zone blocks the remaining room, progressively relax (drop) the worst-
  ranked segmentation pick and retry, so AI-mode's fill guarantee can never be worse than
  classic's own.
- Dispatch on a new `saris_mode` parameter at the single shared choke point
  (`process_image_worker.py`), so the toggle applies to the GUI, webapp, and CLI for free.
- Add the toggle as a radio-button widget (GUI/webapp, mirroring `Imaging_Mode_Widget`) and a
  `--saris-mode` argument (CLI).
- Add `micro-sam` as a hard dependency in `pyproject.toml` (per your explicit choice), import
  it lazily (not eagerly from `lib/__init__.py`) so classic-mode workers never pay its import
  cost.
- Write real unit tests plus a real, executed classic-vs-ai-mode benchmark (per your explicit
  choice to install and run it now, not just write unexecuted tests).

---

## Table of Contents
1. [Executive Summary](#executive-summary)
2. [Tasks Completed](#tasks-completed)
3. [Implementation Details](#implementation-details)
4. [Results & Analysis](#results-analysis)
5. [Challenges & Solutions](#challenges-solutions)
6. [Testing & Validation](#testing-validation)
7. [References](#references)
8. [Next Steps](#next-steps)

---

## 🎯 Executive Summary

SARIS now ships two interchangeable ROI-selection engines behind one `saris_mode` parameter:
**saris-classic** (unchanged sliding-window search) and **saris-ai-mode** (new, under
`lib/ai_mode/`, segmentation-guided via `micro-sam`). The toggle is exposed identically in the
desktop GUI, the Streamlit webapp, and both CLIs. AI-mode is guaranteed to return the requested
`number_samples` ROI count whenever classic mode's own grid search could — verified with a
real, measured, previously-failing case (63 segmented instances collapsing to 3 non-overlapping
picks, needing 2 more; a naive one-pass grid top-up found only 1, a relaxation retry found the
remaining 1). A real, measured classic-vs-ai-mode comparison was run on a real fixture image
(not fabricated): classic finished in 18.6 s / mean criteria score 0.0126; AI-mode (forced to
CPU; see Challenges) finished in 32.9 s / mean criteria score 0.0117, both returning exactly 5
ROIs. `SARIS-SAM/` remains on disk as the co-worker's untracked reference material — not
deleted (not mine to delete), not added to git.

## ✅ Tasks Completed

- [x] Read and understood `SARIS-SAM/` end-to-end (its own `CLAUDE.md` + `doc.md`).
- [x] `lib/ai_mode/` built as a first-class module (not a copy of the sibling project).
- [x] ROI-count guarantee implemented and verified on a real shortfall case, not just a
      synthetic one.
- [x] `saris_mode` toggle wired through the one shared dispatch point into GUI, webapp,
      `run_batch.py`, and the legacy `cli.py`.
- [x] `pyproject.toml` updated (`micro-sam>=1.8.14`, pulling `torch` transitively,
      consistent with how `SARIS-SAM` itself declared it); `uv.lock` regenerated;
      `dockerfile/requirements-{core,webapp}.txt` regenerated (147 new lines each, `streamlit`
      correctly excluded from the core/headless variant).
- [x] Real test suite written (10 new test files) and a real classic-vs-ai-mode benchmark
      executed in this environment, not merely coded.
- [x] A real, unrelated device-compatibility bug was found and fixed along the way (see
      Challenges) — AI-mode's default device auto-detection would otherwise have silently
      crashed on this class of GPU hardware.

## 🔧 Implementation Details

### Feature: `lib/ai_mode/` — segmentation-guided ROI selection

**Chain-of-Thought**: segmentation produces centroids → centroid + `calculate_window_shape`
(shared with classic, same window size for a fair comparison) → clipped top-left window →
scored by the *same* criteria function classic uses (`lib.auto_roi.get_criteria_function`) →
`lib.auto_roi.remove_correlated_roi` (unmodified) for non-overlap de-duplication.

**New files**: `load_segmentation_model.py`, `segment_image.py`,
`calculate_segment_centroids.py`, `calculate_roi_from_centroid.py` (all ported near-verbatim
from `SARIS-SAM`'s own code, adapted to call `lib.auto_roi` directly), `ai_mode.py` (thin
wrapper mirroring `lib/auto_roi/auto_roi.py`), and two pieces of new logic:

**`fill_remaining_rois.py`** — builds classic's sliding-window grid, excludes any candidate
overlapping an already-chosen ROI, scores survivors with the same criteria function, and lets
`remove_correlated_roi` pick the best non-overlapping fill.

**The relaxation loop in `calculate_sam_auto_roi.py`** (the actual fix for requirement #4):

```python
drop_order = _worst_ranked_keys_first( auto_rois, rank )
rois_from_grid_fallback = 0

while len( auto_rois ) < num_samples:
  needed = num_samples - len( auto_rois )
  new_rois = fill_remaining_rois( image_, auto_rois, window_size, jump_step,
                                   criteria_function, rank, needed )

  if len( auto_rois ) + len( new_rois ) >= num_samples or not drop_order:
    auto_rois = auto_rois | new_rois
    break

  worst_key = drop_order.pop( 0 )
  del auto_rois[ worst_key ]
```

A segmentation-chosen ROI's exclusion zone
(`lib.auto_roi.intercept`'s radius·$\sqrt{2}$ around its top-left corner) can itself block off
enough of the image that one top-up pass still falls short. In the limit of dropping every
segmentation pick this reduces to exactly the grid search classic mode itself runs — so AI-mode
can never do worse than classic's own best-effort fill guarantee, by construction.

### Feature: AI-mode's segmentation parameters — fixed in-code constants, not user-configurable

**Revised after the first pass of this work**: Model Type, Segmentation Mode, and Min Segment
Area were initially exposed as configurable fields on all three facades (a `QGroupBox` in the
GUI, an `st.expander` in the webapp, three `run_batch.py` CLI flags, all backed by
`lib/constants.py::AI_Mode_Constants`). Per your explicit follow-up request, all three are now
fixed in-code constants instead — removed entirely from the GUI, webapp, and CLI, and no longer
read from the `arg_`/params dict at all. `AI_Mode_Constants` itself was deleted from
`lib/constants.py`.

| Setting | Fixed value | Defined in |
|---|---|---|
| Model Type | `vit_b_lm` | `lib/ai_mode/load_segmentation_model.py::DEFAULT_MODEL_TYPE` |
| Segmentation Mode | `ais` | `lib/ai_mode/load_segmentation_model.py::DEFAULT_SEGMENTATION_MODE` |
| Min Segment Area | `25` (pixels) | `lib/ai_mode/calculate_segment_centroids.py::DEFAULT_MIN_AREA` |

`lib/ai_mode/calculate_sam_auto_roi.py` now calls `load_segmentation_model(device_=device)` and
`calculate_segment_centroids(instance_labels)` with no overrides, so these three constants are
the only values AI-mode ever runs with — matching exactly the combination this session's unit
tests, slow suite, CLI smoke tests, and benchmark all actually exercised (see the now-struck
caveat below: there is no longer a non-default path to leave unverified). The JSON metadata
`calculate_sam_auto_roi.py` writes per run still records all three values (for reproducibility)
by importing the constants directly rather than threading them through `arg_`.

**What each constant means, for context** (unchanged facts, now describing fixed rather than
selectable behavior):

- **`vit_b_lm`** — the `micro-sam` checkpoint SARIS-SAM settled on after comparing all three
  backbone sizes on its own test image: found more, finer-grained instances than `vit_l_lm` (21
  vs 14) and loaded faster (~82 s vs ~293 s first-load on SARIS-SAM's dev GPU — a one-time
  per-process cost, not per image, from `load_segmentation_model.py`'s `_model_cache`). The
  smallest checkpoint, `vit_t_lm`, was never made selectable in this integration and would have
  needed an extra package (`mobile_sam`) not installed in this environment anyway.
- **`ais`** (Automatic Instance Segmentation) — a small trained decoder consumes the same
  image-encoder embedding SAM already computes and predicts instance-aware masks in one forward
  pass. This is the only segmentation mode this codebase now runs; the alternative,
  `amg` (Automatic Mask Generation), is no longer reachable at all — worth knowing given
  SARIS-SAM's own testing found `amg` returned zero instances on its test image with default
  quality thresholds, so its removal avoids ever hitting that failure mode by default.
- **`25` pixels** — the minimum segmented-instance area to survive before becoming an ROI
  candidate (`region.area >= min_area_` in `calculate_segment_centroids.py`, via
  `skimage.measure.regionprops`). Filters out degenerate micro-masks a segmenter can produce on
  textured/noisy microscopy images. The JSON metadata's `segments-found` (before this filter)
  vs. `centroids-survived-min-area` (after it) fields still make this filter's effect on any
  given image directly inspectable, even though the threshold itself is fixed.

#### Parameters present in the code but still not exposed on any facade

`lib/ai_mode/segment_image.py` still accepts `tile_shape`/`halo` (micro-sam's tiled-segmentation
parameters, for images too large to segment in one pass) and `calculate_sam_auto_roi.py` still
accepts a `device` override (`"cuda"`/`"cpu"`, see the auto-detection fix below) — both read from
the `arg_` dict (`arg_.get("tile_shape")`, `arg_.get("halo")`, `arg_.get("device")`) with no CLI
flag, GUI control, or webapp widget, same as before this revision. Reachable only by calling
`lib.ai_mode.calculate_sam_auto_roi`/`ai_mode` directly with a custom params dict (as this
session's tests and benchmark do).

### Feature: device auto-detection robustness (found during verification, not originally scoped)

**Problem** (measured directly, not hypothesized): `torch.cuda.is_available()` returned `True`
on this machine's GPU (Quadro M1000M, compute capability 5.0), but the installed `torch` wheel
ships kernels only for CC ≥ 7.5. The very first real kernel launch raised
`torch.AcceleratorError: CUDA error: no kernel image is available for execution on the device`
— and because `ai_mode()`'s thin wrapper catches and only `log.debug()`s exceptions (mirroring
`auto_roi.py`'s own pre-existing pattern), this failure was **silently swallowed** by
`run_batch.py --log INFO`: the CLI reported `"Finished: 1/1 succeeded"` while producing zero
output files.

**Fix** (`lib/ai_mode/load_segmentation_model.py`): replaced the bare `torch.cuda.is_available()`
check with a real, cached one-time probe (`torch.zeros((1,1), device="cuda") @ ...`), falling
back to `"cpu"` if that fails:

```python
def _cuda_is_actually_usable():
  if not torch.cuda.is_available(): return False
  try:
    ( torch.zeros((1,1), device="cuda") @ torch.zeros((1,1), device="cuda") ).cpu()
    return True
  except Exception:
    return False
```

Re-verified end-to-end afterward: `run_batch.py --saris-mode ai-mode` (no `--device` override)
now correctly falls back to CPU and produces all expected output files.

## 📈 Results & Analysis

Real, measured, single-image comparison (`tests/test_ai_vs_classic_benchmark.py`, executed in
this session — not estimated):

| Metric | SARIS-classic | SARIS-AI-mode |
|---|---|---|
| Image | Snap-269-Airyscan-0001.tif (2501×2501, real Airyscan fluorescence) | same |
| Config | criteria=classic-contrast, window_scale=0.25, number_samples=5, rank=highest | same |
| Device | CPU (classic is always CPU) | CPU (forced — see below) |
| Wall-clock | 18.551 s | 32.906 s |
| ROI count returned | 5 / 5 | 5 / 5 (1 required a relaxation retry) |
| Mean criteria score | 0.0126 | 0.0117 |
| Median criteria score | 0.0128 | 0.0127 |

**Honest caveats, not glossed over:**
- This is **one image, one configuration** — SARIS-SAM's own much larger benchmarking (14+
  images) found method ranking is image-content-dependent and does not generalize from a
  single run. Treat this table as a verified machinery sanity check with real numbers, not a
  statistically meaningful "winner."
- AI-mode's device was **force-set to `"cpu"`** for this specific benchmark run for safety
  (this machine's 2 GB GPU is far below the ~2.9 GB `vit_b_lm` AIS segmentation is known to
  need on a larger GPU per SARIS-SAM's own measurements) — so the 32.9 s figure is a CPU-vs-CPU
  comparison for runtime, not GPU-accelerated AI-mode. On real deployment hardware with
  adequate VRAM, AI-mode's segmentation step would run on GPU and the runtime balance would
  likely look very different (SARIS-SAM measured AI-mode as *dramatically* faster than classic
  on a 12.5 GB GPU).
- AI-mode's slower-than-classic time here also includes the relaxation retry's extra grid
  rescans, which do not occur when segmentation alone meets the requested count.

## 🐛 Challenges & Solutions

1. **Eager hard-dependency import cost.** Initially wired `lib/__init__.py` to eagerly
   `from . import ai_mode` (mirroring `auto_roi`). Measured directly: this made every
   classic-mode `ProcessPoolExecutor` worker import `torch`/`micro-sam` for free, even when
   never using AI-mode. Fixed by treating `lib.ai_mode` like `lib.gui` already is — imported
   explicitly only at the call sites that actually dispatch to it (`process_image_worker.py`,
   `cli.py`), never from `lib/__init__.py`. Verified: `import lib` now takes ~1.4 s and does
   not import `torch`.
2. **ROI-count shortfall, confirmed twice by real runs, not assumed.** The first version of the
   grid top-up (single pass, no relaxation) failed 3 of 3 real tests, including the classic-
   vs-ai benchmark itself. Root-caused via isolated debug runs (not guessed) to segmentation
   picks' exclusion zones blocking the remaining top-up room. Fixed with the relaxation loop
   above; re-verified with a clean re-run — all 3 tests pass.
3. **Two of my own unit tests used a test fixture crop that was genuinely flat** (pure black
   stitching padding in `tests/images/Experiment-524_stitched_decon.ics - C=0.tif`'s corner/
   center) — not a product bug, a test-data assumption error on my part. Fixed by switching
   those tests to a verified content-rich crop of `Snap-269-Airyscan-0001.tif` instead.
4. **A silent failure mode in the CLI**, described above under device auto-detection — found
   only by actually running the real CLI end-to-end with `--log INFO`, not by code inspection.
5. **Pre-existing, unrelated test failures** (`tests/test_calculate_window_shape.py`, 2 tests)
   were investigated and confirmed (via `git stash`) to fail identically on the unmodified
   branch — not caused by this work, not fixed (out of scope).

## Testing & Validation

- Fast suite (`just test`, `-m "not slow"`): **77 passed**, 2 failed (pre-existing, confirmed
  unrelated), 3 deselected (the new slow AI-mode tests). 10 new test files added:
  `test_get_criteria_function.py`, `test_is_window_above_noise_floor.py`,
  `test_calculate_segment_centroids.py`, `test_calculate_roi_from_centroid.py`,
  `test_fill_remaining_rois.py`, `test_load_segmentation_model.py`,
  `test_calculate_sam_auto_roi.py` (slow), `test_ai_vs_classic_benchmark.py` (slow).
- Slow suite (`just test-ai-mode`): **3 passed** — real `micro-sam` checkpoint download (375
  MB, `vit_b_lm`), real segmentation inference, real ROI-count-guarantee verification
  (including a forced-shortfall case), real benchmark numbers.
- Manual end-to-end smoke tests via the real `run_batch.py` CLI facade: both
  `--saris-mode classic` and `--saris-mode ai-mode` (default auto-detect device, no override)
  produce complete output artifact sets (CSV, overlay PNG, ROI crops, JSON, PDF).
- Numerical stability: not separately re-verified beyond existing coverage; `calculate_auto_roi`'s
  own test suite (unchanged logic, only its criteria-dict lookup was extracted) continues to
  pass.

## References

1. `SARIS-SAM/CLAUDE.md` and `SARIS-SAM/doc.md` — the co-worker's own plan log and mechanism
   explainer, read in full and used as the basis for this port.
2. `micro-sam` (`computational-cell-analytics/micro-sam`, MIT license) — the segmentation
   library used by `lib.ai_mode`.
3. PyTorch CUDA compute-capability support matrix — referenced directly in the
   `torch.AcceleratorError` this session diagnosed and fixed around.

## Next Steps

- `SARIS-SAM/` is still on disk, untracked. Confirm with the co-worker/user whether it should
  be deleted now that its logic has been ported, or kept as reference — not deleted
  unilaterally in this session.
- The GUI/webapp toggle was implemented and compiles cleanly, but could not be visually
  smoke-tested in a browser/display in this headless environment (desktop PyQt6 app needs a
  display; the Streamlit app needs a running server+browser) — recommend a manual check of
  `just start` and `just start-web` before considering the facade work fully golden-path
  verified.
- The classic-vs-ai-mode benchmark here is n=1 image; a real multi-image, multi-criteria sweep
  (as SARIS-SAM itself eventually ran) would be needed before drawing any general conclusion
  about which mode is "better" for this lab's actual datasets.
- `dockerfile/Dockerfile.core`/`Dockerfile.webapp` were not changed; AI-mode inside those
  images will run on CPU only (no CUDA base image) — acceptable for now, flagged for future
  consideration if GPU-accelerated AI-mode in Docker becomes a priority.
