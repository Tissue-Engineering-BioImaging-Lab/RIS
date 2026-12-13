Usage
=====

Interfaces
----------

====================== ================================== ==============================
Interface              Start command                      Entry file
====================== ================================== ==============================
Desktop GUI (PyQt6)    ``just start``                     ``gui.py``
Streamlit web front    ``just start-web``                 ``webapp.py``
Headless batch         ``just batch --input-dir ...``     ``run_batch.py``
Developer sweep        ``just run cli.py``                ``cli.py``
Python module          ``import cli; cli.main({...})``    ``cli.py``
====================== ================================== ==============================

All interfaces call the same engine functions.

Parameters
----------

The engine reads these keys from the parameter dictionary ``arg_``.

======================= ======================== ======================== =========================================================
Key                     Engine default           Allowed values           Meaning
======================= ======================== ======================== =========================================================
``criteria``            ``classic-contrast``     see :doc:`methods/index` Criterion that scores each window
``window_scale``        0.3                      0 to 1                   Window size as a fraction of the image size
``jump_step``           0.02                     0 to 1                   Grid step as a fraction of the window size
``number_samples``      5                        1 or more                Maximum number of ROIs per image
``rank``                ``lowest``               ``highest`` ``lowest``   Which scores the selection prefers
                                                 ``random``
``mode``                ``fluorescent``          any text                 Label written to the metadata
``ris_mode``            ``classic``              ``classic`` ``ai-mode``  Engine that generates candidates
``rose_factor``         5.0                      above 0                  SNR threshold of the Rose prefilter (classic)
``tile_shape``          none                     tuple of two integers    Tile size for the embedding of large images (ai-mode)
``halo``                none                     tuple of two integers    Tile overlap (ai-mode)
``device``              automatic                ``cpu`` ``cuda``         Device of the segmentation model (ai-mode)
======================= ======================== ======================== =========================================================

The defaults of the GUI and of ``cli.py`` differ from the engine defaults.
See pitfall :ref:`P11 <pitfall-p11>`.

Choosing the window scale
-------------------------

The window scale decides how large each ROI is.
It also decides how many ROIs can fit.
Two windows overlap when their top-left corners lie closer than the window height times the square root of two.
A window scale above 0.3 therefore returns few ROIs.
See pitfall :ref:`P14 <pitfall-p14>`.

Choosing the criterion and the rank
-----------------------------------

The criterion defines what a good window means.
The rank defines whether the user wants the highest or the lowest score.

* Use ``classic-contrast`` with ``highest`` to select windows with the widest spread of intensity.
* Use ``classic-contrast`` with ``lowest`` to select the flattest windows that still pass the noise-floor prefilter.
* Use ``signal-entropy`` to select windows with many different gray levels.
* Use ``signal-energy`` to select windows with a high mean intensity.
* Use ``random`` to draw windows without a preference.

The thesis names the three ranking modes descending and ascending and random.
They correspond to ``highest`` and ``lowest`` and ``random``.

The thesis relates each criterion to a type of structure and to a window scale.
The window scale is the percentage of the image side.

====================== ================== ========== ================== ==============================================
Target                 Criterion and rank Window      Synthetic image    Real structures
                                           scale
====================== ================== ========== ================== ==============================================
Boundary regions       Energy and         4% to 8%   Membranes near     Actin in the cell cytoskeleton membrane
                       contrast highest              edges and fibre
                                                     bundles
Homogeneous regions    Contrast lowest    8% to 16%  Large distinct     Cell regions with a lower label signal
                                                     regions
Heterogeneous regions  Entropy highest    4% to 8%   Clusters of small  Mitochondria and chromatin
                                                     regions
Distinct objects       Energy highest     8% to 32%  Blobs with a       Nucleus and single cell
                                                     defined edge
====================== ================== ========== ================== ==============================================

The table is Table 1 of the thesis chapter on RIS.
Smaller windows capture fine local features and can fragment larger structures.
Larger windows integrate broader domains and can include adjacent background or unrelated structures.
The thesis does not give one optimal parameter set.
The scale must match the biological structure and the question.

No criterion separates signal from noise.
See pitfall :ref:`P12 <pitfall-p12>`.

Outputs
-------

For an input file named ``name.ext`` and an output folder ``out`` the engine writes:

.. code-block:: text

   out/
   ├── name.csv                       summary written by save_roi_metadata
   ├── name.pdf                       human-readable report
   ├── name_criteria-<c>_window-scale-<s>.png    location plot
   ├── name_<c>_<s>_<jump>.json       metadata (classic engine)
   ├── csv/
   │   └── name_criteria-<c>_window-scale-<s>.csv   one row per ROI
   └── rois/
       └── name_criteria-<c>_rank-<k>_position-<row>_<col>.(tif|png)

The CSV in the ``csv`` folder has the columns ``position_x`` (column) and ``position_y`` (row) and ``criteria`` and ``criteria_value`` and ``window_scale``.

Use the coordinates of the CSV to measure on the original image.
Do not measure on the exported crops.
See pitfall :ref:`P08 <pitfall-p08>`.

Minimal Python example
----------------------

.. code-block:: python

   import numpy as np
   import lib

   image = lib.image_process.load_any_image("input/sample.tif")
   rois = lib.auto_roi.calculate_auto_roi(
     image,
     {
       "criteria": "classic-contrast",
       "window_scale": 0.25,
       "number_samples": 5,
       "rank": "highest",
     },
     "results/sample.tif",
   )
   for (row, col), (score, window) in rois.items():
     print(row, col, score, window.shape)

The function ``calculate_auto_roi`` raises an exception on failure.
The wrapper ``lib.auto_roi.auto_roi`` catches the exception and returns ``None``.
See pitfall :ref:`P16 <pitfall-p16>`.
