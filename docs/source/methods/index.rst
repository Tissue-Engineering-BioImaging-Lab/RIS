Methods
=======

Each page follows the same ten sections.
The list below follows the order of the pipeline.

Preparation
-----------

.. toctree::
   :maxdepth: 1

   load_image
   window_shape

Classic engine
--------------

.. toctree::
   :maxdepth: 1

   sliding_window
   noise_floor

Scoring criteria
----------------

The criterion names accepted by ``criteria`` are ``classic-contrast`` and ``signal-energy`` and ``signal-entropy`` and ``signal-snr``.

.. toctree::
   :maxdepth: 1

   contrast
   energy
   entropy
   snr

Selection
---------

.. toctree::
   :maxdepth: 1

   overlap_test
   greedy_selection

AI engine
---------

.. toctree::
   :maxdepth: 1

   ai_segmentation
   centroid_window
   grid_fallback

Output and execution
--------------------

.. toctree::
   :maxdepth: 1

   export_normalisation
   outputs
   parallel_batch

Implemented but not connected to the pipeline
---------------------------------------------

These methods exist in ``lib.auto_roi`` and have unit tests.
No production code path calls them at this revision.

.. toctree::
   :maxdepth: 1

   pearson_correlation
   fft_correlation
   glcm
