Troubleshooting and Pitfalls Report
===================================

Scope
-----

This report lists the pitfalls and limitations that a user can meet with the methods of RIS.
The source revision is branch ``henrique_sarissam`` at commit ``698510d`` with the working tree of 2026-10-25.

Each entry has a label.
The label ``executed`` means the behaviour was reproduced in the project virtual environment (Python 3.14.5 and NumPy 2.3.4 and scikit-image 0.26.0).
The label ``source`` means the behaviour was read from the source code and was not executed.
Entries about the segmentation model carry the label ``source`` because the model was not run for this report.

Each method page repeats the entries that concern it in a block named *Troubleshooting*.

How to use this report
----------------------

1. Find the method that produced the unexpected result in :doc:`../methods/index`.
2. Read the *Troubleshooting* block at the end of that page.
3. Follow the link to the entry in this report.

Summary table
-------------

====== =========================================================== =========== ==============================
ID     Pitfall                                                     Evidence    Methods concerned
====== =========================================================== =========== ==============================
P01    Rose SNR prefilter uses one noise estimate per image        source      :doc:`../methods/noise_floor`
P02    Two different noise floors                                  source      :doc:`../methods/noise_floor`
P03    Zero grid step raises ``ZeroDivisionError``                 executed    :doc:`../methods/window_shape`
P04    Non-square images produce non-square windows                executed    :doc:`../methods/window_shape`
P05    12-bit data collapses to 16 gray levels                     executed    :doc:`../methods/load_image`
P06    Multichannel and multipage TIFF files                       executed    :doc:`../methods/load_image`
P07    ``random`` rank is not reproducible                         executed    :doc:`../methods/greedy_selection`
P08    Each exported crop has its own intensity scale              source      :doc:`../methods/export_normalisation`
P09    The same ROI carries two rank numbers                       executed    :doc:`../methods/outputs`
P10    Unknown criterion falls back without a warning              executed    :doc:`../methods/contrast`
P11    GUI and CLI defaults differ from engine defaults            source      :doc:`../usage`
P12    Criteria do not separate signal from noise                  executed    :doc:`../methods/contrast`
P13    Images without a passing window fail with an assertion      executed    :doc:`../methods/noise_floor`
P14    ``number_samples`` is an upper bound                        executed    :doc:`../methods/greedy_selection`
P15    Metadata labels are swapped or hold another quantity        executed    :doc:`../methods/outputs`
P16    Errors are swallowed and the worker reports success         executed    :doc:`../methods/parallel_batch`
P17    Only 8-bit integer arrays reach the engine                  executed    :doc:`../methods/load_image`
P18    The overlap test rejects windows that only touch            executed    :doc:`../methods/overlap_test`
P19    SNR returns zero for constant windows                       executed    :doc:`../methods/snr`
P20    Correlation tests return ``True`` for constant windows      executed    :doc:`../methods/pearson_correlation`
P21    GLCM criteria are disabled and one key is misspelled        source      :doc:`../methods/glcm`
P22    AI mode needs a checkpoint download and a usable device     source      :doc:`../methods/ai_segmentation`
P23    AI mode multiplies model memory by the worker count         source      :doc:`../methods/parallel_batch`
P24    AI-mode grid fallback runs a Python loop over the grid      source      :doc:`../methods/grid_fallback`
P25    Files with the same stem overwrite each other               source      :doc:`../methods/outputs`
P26    Worker fraction differs between ``cli.py`` and the rest     source      :doc:`../methods/parallel_batch`
P27    Energy depends on brightness                                executed    :doc:`../methods/energy`
P28    Unsupported extension or missing file                       executed    :doc:`../methods/load_image`
====== =========================================================== =========== ==============================

Entries
-------

.. _pitfall-p01:

P01 Rose SNR prefilter uses one noise estimate per image
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* source.

The grid path of ``ris-classic`` discards a window when its SNR is below 5 (Rose criterion).
The code computes the SNR as the mean of the window divided by one noise standard deviation.
The noise standard deviation comes from the whole image (Laplacian estimator of Immerkaer).
The SNR of a window therefore depends on the window mean and on the noise of the whole image.
The spread inside the window does not enter the test.

*Consequence:* a bright window with a flat or a structured content passes the prefilter.
A dim window with a mean below 5 times the noise estimate does not pass.
*Action:* inspect the location plot of every image.
Subtract a high background before loading the image when the background mean exceeds 5 times the noise estimate.

.. _pitfall-p02:

P02 Two different noise floors
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* source.

The grid path of ``ris-classic`` uses the Rose SNR test with the threshold 5.
The scalar test ``is_window_above_noise_floor`` uses a standard deviation of 0.2 gray levels.
The scalar test serves ``ris-ai-mode`` and the grid fallback.
The comment of the scalar test states that the threshold is the same as the one of the grid path.
The thresholds and the quantities differ.

*Consequence:* the two engines reject different windows on the same image.
*Action:* compare results of the two engines only with this difference in mind.

.. _pitfall-p03:

P03 Zero grid step raises ZeroDivisionError
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* executed.

The grid step in pixels is ``round(jump_step * window_height)``.
The step is 0 when the window height is below 25 pixels at ``jump_step`` 0.02.
``numpy.arange`` then raises ``ZeroDivisionError``.

Observed result: a 1024 by 1024 image with ``window_scale`` 0.02 gives a window of 20 pixels and a step of 0.
A 64 by 64 image with ``window_scale`` 0.25 gives a window of 16 pixels and a step of 0.
Both runs raise ``ZeroDivisionError``.

*Consequence:* small images and small scales fail.
Through ``lib.auto_roi.auto_roi`` the failure returns ``None`` (see :ref:`P16 <pitfall-p16>`).

*Action:* keep ``window_scale * min(H, W)`` at 25 pixels or more with the default ``jump_step``.
Alternatively raise ``jump_step``.

.. _pitfall-p04:

P04 Non-square images produce non-square windows
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* executed.

The window is ``round(s * H)`` rows by ``round(s * W)`` columns.
An image of 200 by 400 pixels with ``window_scale`` 0.25 gives windows of 50 by 100 pixels.
The overlap test and the plot and the JSON field ``roi-resolution`` use only the number of rows.

Observed result: for a window of 25 by 250 pixels two corners offset by 0 rows and 100 columns overlap but the overlap test returns ``False``.
The JSON metadata of the 200 by 400 image reports a window of 50 by 50 pixels while the stored windows are 50 by 100.

*Consequence:* ROIs can overlap and the reported size is wrong.
*Action:* crop or pad the images to a square before processing when the ROI geometry matters.

.. _pitfall-p05:

P05 12-bit data collapses to 16 gray levels
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* executed.

``img_as_ubyte`` maps 16-bit integers to 8 bits by the range of the container.
A 12-bit camera image stored in a 16-bit file has a maximum of 4095.
The conversion yields values between 0 and 15.

Observed result: an array with values between 0 and 4095 loaded as values between 0 and 15.

*Consequence:* the entropy has an upper bound of 4 bits and not 8 bits.
All criteria operate on 16 gray levels.

*Action:* rescale the data to the full 16-bit range before loading.
Record the original bit depth in the experiment notes.

.. _pitfall-p06:

P06 Multichannel and multipage TIFF files
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* executed for the multichannel case and source for the multipage case.

TIFF files skip the gray conversion.
A colour TIFF keeps its shape of rows by columns by 3.
``view_as_windows`` receives a two-dimensional window shape and raises ``ValueError``.
PNG and JPEG files convert to gray.

Observed result: a colour TIFF loaded with shape (64, 64, 3).
The same data as PNG loaded with shape (64, 64).
A three-dimensional array passed to ``calculate_auto_roi`` raised ``ValueError`` with the message "window_shape is incompatible with arr_in.shape".

Pillow opens the first frame of a multipage TIFF.
The other frames stay unused without a message.

*Action:* export each channel and each frame as a separate single-channel file.

.. _pitfall-p07:

P07 The random rank is not reproducible
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* executed.

``rank = random`` shuffles with ``numpy.random.shuffle`` on the global generator.
The code sets no seed and writes no seed to the metadata.

Observed result: two calls on the same candidates returned different ROI lists.

*Action:* set ``numpy.random.seed`` before the call and record the seed.
With the process pool each worker has its own generator state.
Exact reproduction of a ``random`` batch is not possible in the current code.

.. _pitfall-p08:

P08 Each exported crop has its own intensity scale
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* source.

Each exported ROI is stretched between its own 0th and 99th percentile.
The maximum output value is 254.
Intensities of the crops are not comparable between ROIs or between images.
The top percent of the pixels saturates.

*Action:* measure on the original image at the coordinates of the CSV.
Use the crops only for visual inspection.

.. _pitfall-p09:

P09 The same ROI carries two rank numbers
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* executed for the file names and source for the plot labels.

``plot_rois_location`` labels the ROIs from 1.
``save_segmented_masks`` names the files ``rank-2`` for the first ROI.

Observed result: the first ROI of a run was saved as ``..._rank-2_position-19_7.png``.

*Action:* match plot and file by the position in the file name.

.. _pitfall-p10:

P10 Unknown criterion falls back without a warning
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* executed.

``get_criteria_function`` returns ``calculate_contrast_classic`` for any name that is not in its table.
A misspelled name such as ``signal-entrophy`` runs with ``classic-contrast`` and the output files carry the misspelled name.

Observed result: ``get_criteria_function("nonsense")`` returned ``calculate_contrast_classic``.

*Action:* copy the names from :doc:`../methods/index` and compare the criterion in the output file names with the intended one.

.. _pitfall-p11:

P11 GUI and CLI defaults differ from engine defaults
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* source.

=================== ======================== ====================== ==========================
Parameter           Engine                   GUI                    ``cli.py``
=================== ======================== ====================== ==========================
``rank``            ``lowest``               set by user            ``highest``
``window_scale``    0.3                      0.25                   0.04
``number_samples``  5                        5                      10
=================== ======================== ====================== ==========================

*Action:* pass every parameter explicitly and store the parameter set with the results.

.. _pitfall-p12:

P12 Criteria do not separate signal from noise
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* executed.

Contrast and energy and entropy measure the spread or the level of the gray values.
They do not measure structure.
A window of random noise scores high on contrast and entropy.

Observed result on a 64 by 64 window: uniform random noise has a contrast of 0.293 and an entropy of 7.96 bits.
A window with a sharp step edge (half black and half white) has a contrast of 0.5 and an entropy of 1.0 bit.
The entropy ranks the noise window above the structured window.

*Consequence:* ``highest`` with ``signal-entropy`` selects noisy windows in noisy images.
*Action:* inspect the location plot and combine the criterion with knowledge of the sample.

.. _pitfall-p13:

P13 Images without a passing window fail with an assertion
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* executed.

When every window fails the noise prefilter the candidate list is empty.
The selection stage then raises ``AssertionError("No uncorrelated ROI found!")``.

Observed result: a 256 by 256 image filled with the value 0 raised ``AssertionError``.
A 256 by 256 image filled with the value 9 passed the prefilter and returned ROIs, because the noise estimate is 0 and every window with a mean above 0 passes.

*Action:* treat this ``AssertionError`` as "no window passed the noise floor".

.. _pitfall-p14:

P14 number_samples is an upper bound
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* executed.

Two windows overlap when the distance of their corners is below :math:`\sqrt{2}\,h`.
Corners of valid windows lie within :math:`H-h` rows.
Large windows leave room for few ROIs.

Observed result on a 64 by 64 random image: ``window_scale`` 0.5 with ``number_samples`` 50 returned 1 ROI.
``window_scale`` 1.0 returned 1 ROI.

``ris-ai-mode`` tries to reach the requested number by the grid fallback.
It stops with fewer ROIs when the grid cannot supply them.

*Action:* compare the number of rows in the CSV with ``number_samples``.

.. _pitfall-p15:

P15 Metadata labels are swapped or hold another quantity
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* executed.

* ``original-resolution`` stores the number of rows under ``width`` and the number of columns under ``height``.
  An image of 200 rows and 400 columns was reported as width 200 and height 400.
* ``overlap-centrality`` stores the grid step in pixels as a tuple such as ``(1, 1)`` and not the fraction ``jump_step``.
* The JSON file name of the classic engine contains that tuple including a space and parentheses.
* ``roi-coordinates`` is ``(row, column)``.
  The CSV columns are ``position_x`` for the column and ``position_y`` for the row.

*Action:* read the coordinates by the order stated here.

.. _pitfall-p16:

P16 Errors are swallowed and the worker reports success
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* executed for the wrapper and source for the worker.

``lib.auto_roi.auto_roi`` and ``lib.ai_mode.ai_mode`` catch every exception and write the message at debug level.
They return ``None``.
``process_image_worker`` ignores the return value and returns the status ``success``.
The GUI and the web front end and ``run_batch.py`` then report the image as processed.

Observed result: ``auto_roi`` on a missing file returned ``None`` without an exception.

*Consequence:* an image can fail and appear as successful.
*Action:* count the files in the output folder after a batch and run with log level ``DEBUG`` when a result is missing.

.. _pitfall-p17:

P17 Only 8-bit integer arrays reach the engine
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* executed.

``calculate_auto_roi`` raises ``AssertionError`` for floating-point arrays and for integer arrays that are not ``uint8``.

Observed result: a ``uint16`` array raised ``AssertionError("Image must be an 8-bit image.")``.

*Action:* convert with ``lib.image_process.load_any_image`` before calling the engine.

.. _pitfall-p18:

P18 The overlap test rejects windows that only touch
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* executed.

The test uses the Euclidean distance of the corners against :math:`\sqrt{2}\,h`.
Square windows overlap exactly when the larger coordinate difference is below :math:`h`.
The Euclidean test also flags corner offsets such as :math:`(h, 0)` and :math:`(h, h/2)` where the squares only touch.

Observed result: ``intercept((0,0), (100,0), 100)`` returned ``True``.
``intercept((0,0), (100,50), 100)`` returned ``True``.

*Consequence:* fewer ROIs fit than the geometry allows.

.. _pitfall-p19:

P19 SNR returns zero for constant windows
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* executed.

``calculate_image_snr`` returns 0 when the standard deviation is 0.
A constant bright window has the best possible signal and no noise and receives the score 0.
The value is a linear power ratio and not decibel.
``signal-snr`` is available in ``cli.py`` and in the Python API but not in the GUI.

Observed result: a constant window of value 7 and an all-black window both returned 0.0.

.. _pitfall-p20:

P20 Correlation tests return True for constant windows
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* executed for the constant window and source for the circular correlation.

A constant window has a standard deviation of 0.
The normalisation divides by 0 and the result is not a number.
The comparison with the threshold is false for not-a-number and the functions return ``True`` (correlated).

Observed result: ``are_correlated_fft`` and ``are_correlated_pearson`` returned ``True`` for a constant window and a random window.

``are_correlated_fft`` computes a circular correlation without zero padding.
Shifts wrap around the window edges.
Neither function is called by the pipeline (see :doc:`../methods/pearson_correlation`).

.. _pitfall-p21:

P21 GLCM criteria are disabled and one key is misspelled
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* source.

The four GLCM entries of ``get_criteria_function`` are commented out.
The commented key ``glcm-homogenity`` does not match the function ``calculate_glcm_homogeneity``.
A GLCM name passed as criterion falls back to ``classic-contrast`` (see :ref:`P10 <pitfall-p10>`).

.. _pitfall-p22:

P22 AI mode needs a checkpoint download and a usable device
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* source.

The checkpoint of ``vit_b_lm`` downloads on first use.
A machine without network access and without a cached checkpoint cannot run ``ris-ai-mode``.
The device selection runs a 1 by 1 matrix product on the GPU.
When the product fails the model loads on the CPU.
CPU inference is slower.
The model type and mode and the minimum segment area are constants in the code.

*Action:* run one image with network access before an offline batch.

.. _pitfall-p23:

P23 AI mode multiplies model memory by the worker count
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* source.

The model cache lives inside each process.
:math:`n` workers load :math:`n` copies of the model.

*Action:* lower ``percent_threads_`` of ``process_images_parallel`` or process AI-mode batches in a single process.

.. _pitfall-p24:

P24 AI-mode grid fallback runs a Python loop over the grid
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* source.

``fill_remaining_rois`` loops over every grid position and calls the overlap test against every chosen ROI.
It also computes the standard deviation of every window that survives.
The relaxation loop in ``calculate_sam_auto_roi`` can call it once per dropped segmentation pick.
The zero-step failure of :ref:`P03 <pitfall-p03>` applies to this function as well.

*Consequence:* the fallback is slow on large images with a small ``jump_step``.

.. _pitfall-p25:

P25 Files with the same stem overwrite each other
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* source.

Output names derive from the file name without extension.
``sample.png`` and ``sample.tif`` write to the same output names.
Two runs with the same criterion and window scale into one folder also overwrite each other.

*Action:* use one output folder per run and unique file stems.

.. _pitfall-p26:

P26 Worker fraction differs between cli.py and the rest
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* source.

``process_images_parallel`` uses 75 percent of the cores with a process pool and limits BLAS threads to 1.
``cli.py`` uses 50 percent of the cores with ``multiprocessing.Pool`` and does not limit BLAS threads.

*Action:* use ``run_batch.py`` for production batches.

.. _pitfall-p27:

P27 Energy depends on brightness
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* executed.

Energy is the mean of the squared normalised intensity.
A bright window with a small spread scores higher than a dim window with a large spread.

Observed result: a window filled with 255 has an energy of 1.0.
A window of value 250 with a standard deviation of 0.71 gray levels scores 0.961.

*Action:* use energy only when brightness is the property of interest.

.. _pitfall-p28:

P28 Unsupported extension or missing file
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Evidence:* executed.

``load_any_image`` accepts ``tif`` and ``tiff`` and ``png`` and ``jpg`` and ``jpeg`` in any letter case.
Other extensions raise ``ValueError``.
A missing file raises ``FileNotFoundError``.
The wrappers convert both into ``None`` (see :ref:`P16 <pitfall-p16>`).
The check looks at the last characters of the file name and does not require a dot.
