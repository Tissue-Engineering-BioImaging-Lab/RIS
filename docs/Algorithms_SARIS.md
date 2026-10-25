# Algorithms of SARIS (Scale-Aware Region Identification System)

**Date:** 2026-10-13

**Source revision:** branch `henrique_sarissam` at commit `698510d`

**Scope:** every algorithm implemented in `lib/` and every third-party algorithm that SARIS calls to complete its pipeline.

---

## Table of Contents

1. [Conventions](#1-conventions)
2. [Pipeline Overview](#2-pipeline-overview)
3. [Algorithms Implemented in SARIS](#3-algorithms-implemented-in-saris)
4. [Algorithms Imported from Third-Party Libraries](#4-algorithms-imported-from-third-party-libraries)
5. [Parameters and Defaults](#5-parameters-and-defaults)
6. [Verified Discrepancies and Limitations](#6-verified-discrepancies-and-limitations)
7. [New Innovative Insights](#7-new-innovative-insights)
8. [References](#8-references)

---

## 1. Conventions

An image is a 2-D array $I \in \{0 \dots 255\}^{H \times W}$ (8-bit grayscale). Index $r$ runs over rows and index $c$ runs over columns.

A window (candidate ROI) is the sub-array $w = I[r : r+h \,;\, c : c+b]$ with top-left corner $(r, c)$. Its pixel count is $N = h \cdot b$.

Every statement in sections 3 and 4 was read from the source at the revision above. Statements in section 6 were also reproduced numerically in the project virtual environment (scikit-image 0.26.0 and NumPy 2.3.4 and micro-sam 1.8.14). Section 7 separates recommendations from verified facts.

---

## 2. Pipeline Overview

SARIS has two engines. Both share the scoring and selection stages. Only the source of candidate windows differs.

```text
                      load_any_image  (any format -> uint8 grayscale)
                                  |
                       calculate_window_shape  (h, b, jump step)
                                  |
            +---------------------+----------------------+
            |  saris-classic                             |  saris-ai-mode
            |                                            |
   view_as_windows + strided grid              micro-sam AIS segmentation
            |                                            |
   window_noise_criteria (summed-area table)   regionprops centroids (area >= 25)
            |                                            |
            |                                  calculate_roi_from_centroid
            |                                            |
            |                                  is_window_above_noise_floor
            +---------------------+----------------------+
                                  |
                 get_criteria_function -> score each window
                                  |
              remove_correlated_roi (greedy selection + intercept)
                                  |
                       (ai-mode only) fill_remaining_rois
                       with relaxation of worst-ranked picks
                                  |
     analyze_auto_roi (CSV) | plot_rois_location (PNG) | save_segmented_masks
                       (TIF/PNG) | save_roi_metadata (JSON/PDF)
```

Batch execution of either engine runs through `process_images_parallel` (section 3.11).

---

## 3. Algorithms Implemented in SARIS

### 3.1 Image Loading and 8-bit Conversion

**Source:** `lib/image_process/load_any_image.py`

**Purpose:** convert any supported file into the `uint8` array that every downstream function asserts.

**Procedure:**

1. Route by file extension. TIFF files open through `PIL.Image.open`. PNG and JPEG files open through `skimage.io.imread( as_gray=True )`.
2. Convert the result to a NumPy array.
3. Convert non-native byte order (big-endian 16-bit camera TIFF) to native order. Values do not change.
4. Rescale to 8 bits with `skimage.util.img_as_ubyte` (section 4.2).

Unsupported extensions raise `ValueError`.

### 3.2 Window Geometry

**Source:** `lib/auto_roi/calculate_window_shape.py`

**Purpose:** derive the window size and the grid stride from two scale-free fractions. This is the "scale-aware" component of SARIS: the ROI size follows the image size instead of a fixed pixel count.

$$
h = \operatorname{round}( s \cdot H ) \qquad b = \operatorname{round}( s \cdot W )
$$

$$
\Delta r = \operatorname{round}( j \cdot h ) \qquad \Delta c = \operatorname{round}( j \cdot b )
$$

with window scale $s$ (default 0.25 in the GUI) and jump fraction $j$ (default 0.02). A third dimension is appended when the image has channels.

**Worked example (verified):** $H = W = 1024$ with $s = 0.25$ and $j = 0.02$ gives $h = b = 256$ and $\Delta r = \Delta c = 5$.

### 3.3 Sliding-Window Candidate Generation (saris-classic)

**Source:** `lib/auto_roi/calculate_auto_roi.py`

**Procedure:**

1. `skimage.util.view_as_windows( I, (h, b) )` returns a strided view of shape $(H-h+1) \times (W-b+1) \times h \times b$. No pixel data is copied (section 4.2).
2. The grid keeps every $\Delta r$-th row start and every $\Delta c$-th column start:

$$
\mathcal{R} = \{ 0, \Delta r, 2\Delta r, \dots \} \cap [0, H-h] \qquad \mathcal{C} = \{ 0, \Delta c, 2\Delta c, \dots \} \cap [0, W-b]
$$

3. Each grid position that passes the noise prefilter (section 3.4) is scored (section 3.5) and stored as `{ (r, c) : [score, window] }`.

The number of candidates is $|\mathcal{R}| \cdot |\mathcal{C}|$. The worked example of section 3.2 produces $154 \times 154 = 23\,716$ candidates (verified).

### 3.4 Noise-Floor Prefilter

#### 3.4.1 Vectorised version via Summed-Area Table

**Source:** `lib/auto_roi/window_noise_criteria.py`

**Purpose:** discard windows whose population standard deviation is below a floor without a Python loop over windows.

**Algorithm:** a summed-area table (integral image) \citep{crow1984summed, viola2001rapid} of the image and of its square is built once in $O(HW)$ with two cumulative sums and a zero row and column of padding:

$$
S(r, c) = \sum_{r' < r} \sum_{c' < c} I(r', c') \qquad Q(r, c) = \sum_{r' < r} \sum_{c' < c} I(r', c')^2
$$

The sum over any window then costs four look-ups:

$$
\Sigma_w = S(r+h, c+b) - S(r, c+b) - S(r+h, c) + S(r, c)
$$

and identically $\Sigma^{2}_w$ from $Q$. The window moments follow:

$$
\mu_w = \frac{\Sigma_w}{N} \qquad \sigma_w = \sqrt{ \max\!\left( \frac{\Sigma^{2}_w}{N} - \mu_w^2 ,\; 0 \right) }
$$

The tables use `int64`. For `uint8` input the integer sums are exact. The $\max(\cdot, 0)$ clamp removes negative variance from floating-point cancellation. All look-ups are broadcast over $\mathcal{R} \times \mathcal{C}$ at once. The function returns a boolean mask $\sigma_w \geq 0.015$.

**Complexity:** $O(HW + |\mathcal{R}||\mathcal{C}|)$ instead of $O(|\mathcal{R}||\mathcal{C}| \cdot hb)$ for a per-window `numpy.std`.

#### 3.4.2 Scalar version

**Source:** `lib/auto_roi/is_window_above_noise_floor.py`

**Purpose:** the same test for one window at a time. AI mode and the grid fallback use it because their candidate sets are small. It computes `numpy.std( window, ddof=0, dtype=float32 ) >= 0.2`. The threshold differs from section 3.4.1 (see section 6).

### 3.5 Window Scoring Criteria

**Dispatcher:** `lib/auto_roi/get_criteria_function.py` maps a criterion name to a scoring function. Both engines call this single mapping. An unknown name falls back to `classic-contrast` without a warning.

| Name | Function | Formula | Range |
| --- | --- | --- | --- |
| `classic-contrast` | `calculate_contrast_classic` | $\sigma_w / 255$ | $[0 \,;\, 0.5]$ |
| `signal-energy` | `calculate_image_energy` | $\frac{1}{N}\sum (x/255)^2$ | $[0 \,;\, 1]$ |
| `signal-entropy` | `calculate_image_entropy` | $-\sum_k p_k \log_2 p_k$ | $[0 \,;\, 8]$ bits |
| `signal-snr` | `calculate_image_snr` | $\mu_w^2 / \sigma_w^2$ | $[0 \,;\, \infty)$ |

The GUI exposes the first three (`Parameter_Constants.CRITERIA_OPTIONS`). `cli.py` also accepts `signal-snr`.

#### 3.5.1 Classic (RMS) Contrast

$$
C_{\mathrm{RMS}} = \frac{1}{255} \sqrt{ \frac{1}{N} \sum_{i=1}^{N} ( x_i - \mu_w )^2 }
$$

This is the RMS contrast of \citet{peli1990contrast} on intensities normalised to $[0 \,;\, 1]$. The code divides the standard deviation of the raw window by 255 instead of dividing every pixel first. The identity $\operatorname{std}(x/255) = \operatorname{std}(x)/255$ makes both equal and avoids a full `float32` copy.

#### 3.5.2 Signal Energy

$$
E = \frac{1}{N} \sum_{i=1}^{N} \left( \frac{x_i}{255} \right)^2 = \frac{1}{255^2 N} \sum_{i=1}^{N} x_i^2
$$

This is the mean signal power. Unlike $C_{\mathrm{RMS}}$ it depends on the mean: $E = \mu^2 + \sigma^2$ in normalised units. The division by $255^2$ is applied once after the reduction.

#### 3.5.3 Shannon Entropy

$$
H_w = -\sum_{k : p_k > 0} p_k \log_2 p_k \qquad p_k = \frac{n_k}{N}
$$

with $n_k$ the count of pixels of value $k \in \{0 \dots 255\}$ \citep{shannon1948mathematical}. The histogram comes from `numpy.bincount` on the integer values. Each grey level gets its own bin. The docstring documents why this replaces a float histogram: 256 bins over $[0 \,;\, 1]$ do not align 1:1 with the 256 values $k/255$.

#### 3.5.4 Power Signal-to-Noise Ratio

$$
\mathrm{SNR} = \frac{\mu_w^2}{\sigma_w^2}
$$

returned as a linear ratio (not dB). It equals the inverse squared coefficient of variation. It returns 0 when $\sigma_w = 0$. The equivalent in decibels is $10 \log_{10} \mathrm{SNR}$.

### 3.6 Overlap Test (`intercept`)

**Source:** `lib/auto_roi/intercept.py`

Two windows with top-left corners $p_1$ and $p_2$ are declared overlapping when

$$
\lVert p_1 - p_2 \rVert_2 < \sqrt{2} \, h
$$

**Geometric property (derived and verified):** two axis-aligned squares of side $h$ overlap if and only if $\lVert p_1 - p_2 \rVert_\infty < h$. Because $\lVert \cdot \rVert_2 \leq \sqrt{2} \lVert \cdot \rVert_\infty$ every overlapping pair satisfies the test. The test is therefore conservative: it never misses an overlap of square windows. It also rejects some pairs that do not overlap. Example: offsets $(h, h/2)$ give distance $1.118\,h < 1.414\,h$ and are flagged although the squares only touch.

### 3.7 Greedy Non-Overlapping Selection (`remove_correlated_roi`)

**Source:** `lib/auto_roi/remove_correlated_roi.py`

**Purpose:** pick at most $K$ (`number_samples`) mutually non-overlapping windows that best satisfy the ranking rule.

**Algorithm:** this is greedy non-maximum suppression \citep{neubeck2006efficient} with the overlap test of section 3.6 in place of an IoU threshold.

```text
order candidates:  "highest" -> score descending
                   "lowest"  -> score ascending
                   "random"  -> numpy.random.shuffle
discarded[*] <- False ; selected <- {}
for i in order:
    if discarded[i]: continue
    selected <- selected + {i}
    if |selected| = K: stop
    for j after i: if intercept(i, j): discarded[j] <- True
```

**Complexity:** $O(n \log n)$ for the sort and $O(nK)$ to $O(n^2)$ for the suppression loop in the worst case ($n$ = number of candidates).

**Note on the name:** the function does not compute a correlation. It removes spatially overlapping windows. The correlation-based tests of section 3.12 are not called by it.

### 3.8 Segmentation-Guided Candidates (saris-ai-mode)

**Source:** `lib/ai_mode/calculate_sam_auto_roi.py`

AI mode replaces the regular grid of section 3.3 with one candidate per segmented object. Every later stage is the same code as saris-classic.

#### 3.8.1 Segmentation

`load_segmentation_model` loads the micro-sam model `vit_b_lm` in mode `ais` (section 4.1). The model pair is cached per process and per device. `segment_image` returns an instance label image (0 = background and $1 \dots M$ = objects).

**CUDA usability probe:** `_cuda_is_actually_usable` runs a $1 \times 1$ matrix product on the GPU. `torch.cuda.is_available()` alone does not detect a wheel without kernels for the GPU compute capability. On failure the model loads on CPU. The result is cached for the process.

#### 3.8.2 Centroid Extraction

**Source:** `lib/ai_mode/calculate_segment_centroids.py`

For each instance with area $\geq 25$ px (`DEFAULT_MIN_AREA`) the centroid from `skimage.measure.regionprops` is kept:

$$
( \bar r_m , \bar c_m ) = \frac{1}{|\Omega_m|} \sum_{(r,c) \in \Omega_m} (r, c)
$$

#### 3.8.3 Centroid to Window

**Source:** `lib/ai_mode/calculate_roi_from_centroid.py`

$$
r = \operatorname{clip}\!\left( \operatorname{round}( \bar r - h/2 ) ,\; 0 ,\; H - h \right) \qquad c = \operatorname{clip}\!\left( \operatorname{round}( \bar c - b/2 ) ,\; 0 ,\; W - b \right)
$$

The clip keeps the window inside the image. Near a border the window is no longer centred on the object. Two centroids mapping to the same corner keep only the first.

#### 3.8.4 Grid Fallback with Relaxation

**Source:** `lib/ai_mode/fill_remaining_rois.py` and `_worst_ranked_keys_first`

When segmentation yields fewer than $K$ non-overlapping windows the shortfall is filled from the classic grid:

1. Build the grid of section 3.3.
2. Drop grid positions that `intercept` any ROI already chosen.
3. Apply the scalar noise test and score the rest.
4. Select the best $K - |\text{selected}|$ with `remove_correlated_roi`.

If the fill still falls short the loop removes the worst-ranked segmentation pick (lowest score for `highest` and highest score for `lowest` and insertion order for `random`) to free its exclusion zone and retries. With all segmentation picks removed the procedure reduces to the classic grid search. The code comment records the measured case that motivated this loop: 63 instances collapsed to 3 non-overlapping picks.

The JSON metadata records `segments-found` and `centroids-survived-min-area` and `rois-from-segmentation` and `rois-from-grid-fallback` for traceability.

### 3.9 Percentile Normalisation for Export

**Source:** `lib/image_process/normalize_to_uint8.py` (called by `save_segmented_masks.py`)

$$
y = \left\lfloor 254 \cdot \operatorname{clip}\!\left( \frac{x - P_{\ell}}{P_{u} - P_{\ell}} ,\; 0 ,\; 1 \right) \right\rfloor
$$

with $P_\ell$ and $P_u$ the percentiles of the window. The export uses $\ell = 0$ and $u = 99$. If $P_u = P_\ell$ the window is only clipped. The result is written as TIF (`tifffile`) and PNG (`matplotlib.pyplot.imsave`).

### 3.10 ROI Rendering and Tabular Output

- `plot_rois_location` draws each selected ROI as an $h \times h$ rectangle with its rank label on the native-resolution image through `PIL.ImageDraw`. No resampling takes place.
- `analyze_auto_roi` writes one CSV row per ROI (`position_x` = column and `position_y` = row and criterion and score and window scale) through `pandas.DataFrame.to_csv`.
- `save_roi_metadata` writes the JSON record and the PDF summary.

### 3.11 Parallel Batch Execution

**Source:** `lib/processing/process_images_parallel.py` and `process_image_worker.py`

- One task per image is submitted to a `concurrent.futures.ProcessPoolExecutor` with $\max(1, \lfloor 0.75 \cdot n_{\text{cores}} \rfloor)$ workers.
- Each worker sets `OMP_NUM_THREADS` and four related variables to 1 at start-up and runs the engine inside `threadpoolctl.threadpool_limits(1)`. This prevents oversubscription: without it each process could start a BLAS thread pool sized to all cores.
- Results are collected with `as_completed`. An abort callback cancels pending futures. A crash in one worker is recorded as an error and does not stop the batch.
- `lib.ai_mode` is imported inside the worker only when AI mode is selected. Classic runs never load PyTorch.

### 3.12 Implemented but Not Connected to the Pipeline

These functions are exported by `lib.auto_roi` and have unit tests. No production code path calls them at this revision (verified with `grep`).

#### 3.12.1 Pearson Correlation Test

`are_correlated_pearson` returns `True` when $|\rho| \geq 0.3$ with

$$
\rho = \frac{ \sum (x_i - \bar x)( y_i - \bar y ) }{ \sqrt{ \sum (x_i - \bar x)^2 } \sqrt{ \sum (y_i - \bar y)^2 } }
$$

computed by `skimage.measure.pearson_corr_coeff` \citep{pearson1895note}.

#### 3.12.2 FFT Cross-Correlation Test

`are_correlated_fft` z-normalises both windows and computes

$$
R = \frac{1}{N} \, \mathcal{F}^{-1}\!\left\{ \mathcal{F}\{ \tilde w_1 \} \cdot \overline{ \mathcal{F}\{ \tilde w_2 \} } \right\}
$$

via `numpy.fft.fft2` and `ifft2` \citep{cooley1965algorithm}. It returns `True` when $\max |R| \geq 0.3$. Without zero padding this is a circular correlation: shifts wrap around the window edges. $R$ at zero shift equals the Pearson coefficient of section 3.12.1.

#### 3.12.3 GLCM Haralick Features

`calculate_glcm_contrast` and `calculate_glcm_energy` and `calculate_glcm_entropy` and `calculate_glcm_homogeneity` build a symmetric grey-level co-occurrence matrix with 256 levels and distance 1 at angles $0$ and $\pi/4$ and $\pi/2$ and $3\pi/4$ \citep{haralick1973textural}. Each returns the mean over the four angles of the corresponding `graycoprops` value. Their entries in `get_criteria_function` are commented out. The commented key `glcm-homogenity` also does not match the function name `calculate_glcm_homogeneity`.

---

## 4. Algorithms Imported from Third-Party Libraries

### 4.1 micro-sam (Segment Anything for Microscopy)

**Version:** micro-sam 1.8.14. **Used by:** `lib/ai_mode`.

| Component | Algorithm |
| --- | --- |
| `vit_b_lm` | Segment Anything image encoder \citep{kirillov2023segment} with a ViT-B backbone \citep{dosovitskiy2021image} fine-tuned by \citet{archit2025segment} on light-microscopy data. Default model of micro-sam (`micro_sam/util.py` `_DEFAULT_MODEL`). Checkpoints download from the BioImage.IO bucket on first use. |
| `ais` mode | Automatic Instance Segmentation: an additional decoder predicts three maps from the image embedding: foreground probability and normalised distance to the object centre and normalised distance to the object boundary. |
| AIS post-processing | `torch_em.util.segmentation.watershed_from_center_and_boundary_distances` (read from source): Gaussian smoothing of the distance maps ($\sigma = 1.6$); foreground mask = foreground $> 0.5$; seeds = connected components of (centre distance $< 0.5$) $\wedge$ (boundary distance $< 0.5$) inside the foreground; seeded watershed \citep{beucher1979use} on the boundary-distance map restricted to the foreground. |

SARIS passes no `generate_kwargs`. The library defaults above apply. `tile_shape` and `halo` enable tiled embedding for large images when supplied.

### 4.2 scikit-image 0.26.0

| Function | Algorithm | Used in |
| --- | --- | --- |
| `skimage.util.view_as_windows` | Strided view of all overlapping windows (`numpy.lib.stride_tricks.as_strided`); zero copy | 3.3 and 3.8.4 |
| `skimage.util.img_as_ubyte` | Dtype-range rescale: `uint16` $\to$ `uint8` by a right shift of 8 bits ($x \gg 8$); float in $[0 \,;\, 1]$ $\to$ $\operatorname{round}(255x)$ | 3.1 |
| `skimage.io.imread( as_gray=True )` | RGB to luminance $Y = 0.2125R + 0.7154G + 0.0721B$ (from `skimage/color/colorconv.py`) returned as float in $[0 \,;\, 1]$ | 3.1 |
| `skimage.measure.regionprops` | Per-label area (pixel count) and centroid (mean coordinate) | 3.8.2 |
| `skimage.feature.graycomatrix` / `graycoprops` | GLCM \citep{haralick1973textural}; `graycoprops` normalises the matrix to sum 1 before computing properties; its entropy uses the natural logarithm | 3.12.3 |
| `skimage.measure.pearson_corr_coeff` | Pearson coefficient and p-value | 3.12.1 |

Reference implementation: \citet{van_der_walt2014scikit}.

### 4.3 NumPy 2.3.4

| Function | Algorithm | Used in |
| --- | --- | --- |
| `numpy.cumsum` (two axes) | Construction of the summed-area table | 3.4.1 |
| `numpy.std( ddof=0 )` | Population standard deviation | 3.4.2 and 3.5.1 and 3.5.4 |
| `numpy.bincount` | Integer histogram in one linear pass | 3.5.3 |
| `numpy.fft.fft2` / `ifft2` | Fast Fourier transform \citep{cooley1965algorithm} (pocketfft backend) | 3.12.2 |
| `numpy.percentile` | Linear-interpolation percentile (NumPy default method `linear`) | 3.9 |
| `numpy.random.shuffle` | Fisher-Yates permutation on the global unseeded generator | 3.7 |

Reference implementation: \citet{harris2020array}.

### 4.4 Other Libraries

| Library | Function | Role |
| --- | --- | --- |
| PyTorch | `torch.cuda.is_available` and a $1 \times 1$ matmul | Device selection (3.8.1) |
| Pillow | `Image.open` and `ImageDraw.rectangle` and `ImageDraw.text` | TIFF decoding (3.1) and ROI rendering (3.10) |
| tifffile | `imwrite` | TIF export of ROIs (3.9) |
| matplotlib | `pyplot.imsave( cmap="gray" )` | PNG export of ROIs (3.9) |
| pandas | `DataFrame.to_csv` | CSV export (3.10) |
| threadpoolctl | `threadpool_limits(1)` | BLAS thread pinning (3.11) |
| Python stdlib | `concurrent.futures.ProcessPoolExecutor` | Process-level parallelism (3.11) |

---

## 5. Parameters and Defaults

| Parameter | Key in `arg_` | Engine default | GUI default | Fixed in code |
| --- | --- | --- | --- | --- |
| Criterion | `criteria` | `classic-contrast` | `signal-energy` (README) | |
| Window scale $s$ | `window_scale` | 0.3 | 0.25 | |
| Jump fraction $j$ | `jump_step` | 0.02 | | |
| Number of ROIs $K$ | `number_samples` | 5 | 5 | |
| Ranking | `rank` | `lowest` | | |
| Engine | `saris_mode` | `classic` | `classic` | |
| Noise floor (grid) | | | | 0.015 |
| Noise floor (scalar) | | | | 0.2 |
| Overlap radius factor | | | | $\sqrt{2}$ |
| Minimum segment area | | | | 25 px |
| Segmentation model / mode | | | | `vit_b_lm` / `ais` |
| Worker fraction | | | | 0.75 of cores |
| Export percentiles | | | | 0 and 99 |

---

## 6. Verified Discrepancies and Limitations

Each item was confirmed by reading the source and where marked by execution in `.venv`.

1. **Noise-floor scale (executed).** The comment in `window_noise_criteria.py` states the threshold $0.015 \approx 4/255$ applies to a standard deviation normalised by 255. The code compares the raw `uint8` standard deviation. The intended raw threshold is $0.015 \times 255 \approx 3.8$ grey levels. The applied raw threshold is 0.015 grey levels: a factor of 255 lower. A $100 \times 100$ window with one pixel differing by 1 grey level ($\sigma \approx 0.01$) is rejected. A difference of 2 grey levels passes. The filter removes only constant or near-constant windows.
2. **Two different noise floors.** The grid path uses 0.015 and the scalar path (AI mode and grid fallback) uses 0.2. The comment in `is_window_above_noise_floor.py` states "same threshold". The two engines therefore filter candidates differently.
3. **Rose criterion value.** The comment cites a Rose threshold of 4. \citet{rose1948sensitivity} reports a value of about 5 for the human observer. Whichever value is chosen should be documented with its source.
4. **Zero jump step (executed).** When $\operatorname{round}(j \cdot h) = 0$ (for $j = 0.02$ this happens for $h < 25$ px) `numpy.arange` raises `ZeroDivisionError`. Example: $H = 1024$ and $s = 0.02$ gives $h = 20$ and step 0. `auto_roi` catches the exception and returns `None` with a debug-level log only.
5. **Non-square windows (executed).** For $H \neq W$ the window is $h \times b$ with $h \neq b$. `intercept` and `plot_rois_location` and the JSON `roi-resolution` use only $h$. For a $25 \times 250$ window two corners offset by $(0, 100)$ overlap but are not flagged. The rendered box is $h \times h$ and the JSON height equals $h$.
6. **12-bit and 16-bit data (executed).** `img_as_ubyte` maps `uint16` by $x \gg 8$. A 12-bit camera image stored in a 16-bit container (maximum 4095) maps to $\{0 \dots 15\}$. Contrast and entropy scores are then computed on 16 grey levels. Entropy is bounded by 4 bits instead of 8.
7. **Multi-channel TIFF.** TIFF files bypass the `as_gray` conversion. An RGB TIFF stays $H \times W \times 3$. `view_as_windows` with a 2-D window shape then fails on a 3-D array. Multi-page TIFF files load only the first page through Pillow.
8. **Reproducibility of `random` ranking.** `numpy.random.shuffle` uses the global generator without a seed. Two runs with `rank = random` give different ROIs and no seed is recorded in the metadata.
9. **Per-ROI export normalisation.** Each exported ROI is stretched by its own percentiles (section 3.9). Intensities in the exported TIF/PNG are not comparable between ROIs or between images. Quantitative measurements should use the original image at the coordinates in the CSV. The maximum output value is 254 and not 255.
10. **Rank label mismatch.** `plot_rois_location` labels ROIs `index + 1`. `save_segmented_masks` names files `rank-{index + 2}`. The same ROI carries two different ranks.
11. **Silent criterion fallback.** An unknown criterion name returns `calculate_contrast_classic` without a warning.
12. **Differing defaults.** The engine default `rank` is `lowest` and `cli.py` uses `highest`. The engine default `window_scale` is 0.3 and the GUI default is 0.25.
13. **GPU memory in AI mode.** The model cache lives per process. With $n$ workers in section 3.11 each worker loads its own ViT-B. This multiplies GPU or CPU memory by $n$.

---

## 7. New Innovative Insights

These are recommendations. They are not implemented. Each rests on a verified fact cited in brackets.

1. **Exact overlap test at equal cost.** Replace the Euclidean test by the exact rectangle test $|r_1 - r_2| < h \wedge |c_1 - c_2| < b$. It removes the false rejections of section 3.6 and fixes item 5 of section 6 together. [Section 3.6 derivation; execution of item 5.]
2. **Score every criterion from the summed-area table.** The tables $S$ and $Q$ already give $\mu_w$ and $\sigma_w$ for every grid window. RMS contrast ($\sigma_w/255$) and energy ($(\Sigma^2_w/N)/255^2$) and SNR ($\mu_w^2/\sigma_w^2$) are closed-form functions of these moments. The Python loop over windows in `calculate_auto_roi` could be removed for three of the four criteria. [Formulas of sections 3.4.1 and 3.5.]
3. **Bit-depth-aware loading.** Rescale by the actual data maximum (or the declared `BitsPerSample` tag) instead of the container range to avoid the 16-level quantisation of item 6. Recording the original bit depth in the JSON metadata would make the conversion traceable. [Execution of item 6.]
4. **Seeded generator.** Pass a `numpy.random.Generator` built from a user seed into `remove_correlated_roi` and store the seed in the metadata. [Item 8.]
5. **Noise floor in physical units.** Express the floor in the units the comment intends (normalised $\sigma$) or estimate the camera noise from the image (for example the median absolute deviation of a high-pass residual) so the threshold adapts per acquisition. [Items 1 and 2.]
6. **Use of the unconnected correlation tests.** `are_correlated_fft` and `are_correlated_pearson` could implement what the name `remove_correlated_roi` suggests: reject windows whose content is redundant even when they do not overlap. Linear (zero-padded) correlation would avoid the wrap-around of section 3.12.2. [Section 3.12.]

---

## 8. References

```latex
@inproceedings{crow1984summed,
  author    = {Crow, Franklin C.},
  title     = {Summed-area tables for texture mapping},
  booktitle = {Proceedings of the 11th Annual Conference on Computer Graphics and Interactive Techniques ({SIGGRAPH} '84)},
  pages     = {207--212},
  publisher = {ACM},
  year      = {1984},
  doi       = {10.1145/800031.808600}
}

@inproceedings{viola2001rapid,
  author    = {Viola, Paul and Jones, Michael},
  title     = {Rapid object detection using a boosted cascade of simple features},
  booktitle = {Proceedings of the 2001 {IEEE} Computer Society Conference on Computer Vision and Pattern Recognition ({CVPR} 2001)},
  volume    = {1},
  pages     = {I--511--I--518},
  publisher = {IEEE},
  year      = {2001},
  doi       = {10.1109/CVPR.2001.990517}
}

@article{peli1990contrast,
  author  = {Peli, Eli},
  title   = {Contrast in complex images},
  journal = {Journal of the Optical Society of America A},
  volume  = {7},
  number  = {10},
  pages   = {2032--2040},
  year    = {1990},
  doi     = {10.1364/JOSAA.7.002032}
}

@article{shannon1948mathematical,
  author  = {Shannon, Claude E.},
  title   = {A mathematical theory of communication},
  journal = {The Bell System Technical Journal},
  volume  = {27},
  number  = {3},
  pages   = {379--423},
  year    = {1948},
  doi     = {10.1002/j.1538-7305.1948.tb01338.x}
}

@article{rose1948sensitivity,
  author  = {Rose, Albert},
  title   = {The sensitivity performance of the human eye on an absolute scale},
  journal = {Journal of the Optical Society of America},
  volume  = {38},
  number  = {2},
  pages   = {196--208},
  year    = {1948},
  doi     = {10.1364/JOSA.38.000196}
}

@article{haralick1973textural,
  author  = {Haralick, Robert M. and Shanmugam, K. and Dinstein, Its'hak},
  title   = {Textural features for image classification},
  journal = {{IEEE} Transactions on Systems, Man, and Cybernetics},
  volume  = {SMC-3},
  number  = {6},
  pages   = {610--621},
  year    = {1973},
  doi     = {10.1109/TSMC.1973.4309314}
}

@inproceedings{neubeck2006efficient,
  author    = {Neubeck, Alexander and Van Gool, Luc},
  title     = {Efficient non-maximum suppression},
  booktitle = {18th International Conference on Pattern Recognition ({ICPR} 2006)},
  volume    = {3},
  pages     = {850--855},
  publisher = {IEEE},
  year      = {2006},
  doi       = {10.1109/ICPR.2006.479}
}

@article{pearson1895note,
  author  = {Pearson, Karl},
  title   = {Note on regression and inheritance in the case of two parents},
  journal = {Proceedings of the Royal Society of London},
  volume  = {58},
  pages   = {240--242},
  year    = {1895},
  doi     = {10.1098/rspl.1895.0041}
}

@article{cooley1965algorithm,
  author  = {Cooley, James W. and Tukey, John W.},
  title   = {An algorithm for the machine calculation of complex {Fourier} series},
  journal = {Mathematics of Computation},
  volume  = {19},
  number  = {90},
  pages   = {297--301},
  year    = {1965},
  doi     = {10.1090/S0025-5718-1965-0178586-1}
}

@inproceedings{kirillov2023segment,
  author    = {Kirillov, Alexander and Mintun, Eric and Ravi, Nikhila and Mao, Hanzi and Rolland, Chloe and Gustafson, Laura and Xiao, Tete and Whitehead, Spencer and Berg, Alexander C. and Lo, Wan-Yen and Doll{\'a}r, Piotr and Girshick, Ross},
  title     = {Segment Anything},
  booktitle = {Proceedings of the {IEEE/CVF} International Conference on Computer Vision ({ICCV})},
  pages     = {3992--4003},
  publisher = {IEEE},
  year      = {2023},
  doi       = {10.1109/ICCV51070.2023.00371}
}

@inproceedings{dosovitskiy2021image,
  author    = {Dosovitskiy, Alexey and Beyer, Lucas and Kolesnikov, Alexander and Weissenborn, Dirk and Zhai, Xiaohua and Unterthiner, Thomas and Dehghani, Mostafa and Minderer, Matthias and Heigold, Georg and Gelly, Sylvain and Uszkoreit, Jakob and Houlsby, Neil},
  title     = {An image is worth 16x16 words: Transformers for image recognition at scale},
  booktitle = {International Conference on Learning Representations ({ICLR})},
  year      = {2021},
  url       = {https://openreview.net/forum?id=YicbFdNTTy}
}

@article{archit2025segment,
  author  = {Archit, Anwai and Freckmann, Luca and Nair, Sushmita and Khalid, Nabeel and Hilt, Paul and Rajashekar, Vikas and Freitag, Marei and Teuber, Carolin and Spitzner, Melanie and Tapia Contreras, Constanza and Buckley, Genevieve and von Haaren, Sebastian and Gupta, Sagnik and Grade, Marian and Wirth, Matthias and Schneider, G{\"u}nter and Dengel, Andreas and Ahmed, Sheraz and Pape, Constantin},
  title   = {Segment Anything for Microscopy},
  journal = {Nature Methods},
  volume  = {22},
  pages   = {579--591},
  year    = {2025},
  doi     = {10.1038/s41592-024-02580-4}
}

@inproceedings{beucher1979use,
  author    = {Beucher, Serge and Lantu{\'e}joul, Christian},
  title     = {Use of watersheds in contour detection},
  booktitle = {International Workshop on Image Processing: Real-time Edge and Motion Detection/Estimation},
  address   = {Rennes, France},
  year      = {1979}
}

@article{van_der_walt2014scikit,
  author  = {van der Walt, St{\'e}fan and Sch{\"o}nberger, Johannes L. and Nunez-Iglesias, Juan and Boulogne, Fran{\c{c}}ois and Warner, Joshua D. and Yager, Neil and Gouillart, Emmanuelle and Yu, Tony and {the scikit-image contributors}},
  title   = {scikit-image: image processing in {Python}},
  journal = {PeerJ},
  volume  = {2},
  pages   = {e453},
  year    = {2014},
  doi     = {10.7717/peerj.453}
}

@article{harris2020array,
  author  = {Harris, Charles R. and Millman, K. Jarrod and van der Walt, St{\'e}fan J. and Gommers, Ralf and Virtanen, Pauli and Cournapeau, David and Wieser, Eric and Taylor, Julian and Berg, Sebastian and Smith, Nathaniel J. and Kern, Robert and Picus, Matti and Hoyer, Stephan and van Kerkwijk, Marten H. and Brett, Matthew and Haldane, Allan and Fern{\'a}ndez del R{\'\i}o, Jaime and Wiebe, Mark and Peterson, Pearu and G{\'e}rard-Marchant, Pierre and Sheppard, Kevin and Reddy, Tyler and Weckesser, Warren and Abbasi, Hameer and Gohlke, Christoph and Oliphant, Travis E.},
  title   = {Array programming with {NumPy}},
  journal = {Nature},
  volume  = {585},
  number  = {7825},
  pages   = {357--362},
  year    = {2020},
  doi     = {10.1038/s41586-020-2649-2}
}
```
