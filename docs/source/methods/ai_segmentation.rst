Segmentation-guided candidates (AI mode)
========================================

Source: ``lib/ai_mode/calculate_sam_auto_roi.py`` and ``load_segmentation_model.py`` and ``segment_image.py`` and ``calculate_segment_centroids.py``

What is this method
-------------------

The ``ris-ai-mode`` engine replaces the regular grid with one candidate per segmented object.
A segmentation model from micro-sam labels the objects of the image.
The centroid of each object becomes the centre of a candidate window.

What is this method used for
----------------------------

A grid places windows on background when objects are sparse.
The segmentation engine places windows on objects.
Scoring and selection after the candidate stage are the same as in the classic engine.

How to use this method
----------------------

The user sets ``ris_mode`` to ``ai-mode``.
The optional keys are ``tile_shape`` and ``halo`` for large images and ``device`` for ``cpu`` or ``cuda``.

.. code-block:: python

   from lib.ai_mode import calculate_sam_auto_roi
   rois = calculate_sam_auto_roi(
     image,
     {"criteria": "classic-contrast", "window_scale": 0.1,
      "number_samples": 5, "rank": "highest", "device": "cpu"},
     "results/sample.tif",
   )

Requirements:

* PyTorch and micro-sam installed.
* Network access on the first run to download the checkpoint.
* Memory for one copy of the model per process.

How to interpret the results
----------------------------

The JSON metadata holds four counters:

``segments-found``
   Number of instances in the label image.

``centroids-survived-min-area``
   Number of instances with 25 pixels or more.

``rois-from-segmentation``
   Number of final ROIs that came from objects.

``rois-from-grid-fallback``
   Number of final ROIs that came from the grid fallback (:doc:`grid_fallback`).

A large share of fallback ROIs means the segmentation did not provide enough separate objects.
Zero segments means the result equals a classic grid search with the scalar noise floor.

The logic in simple terms
-------------------------

1. A neural network looks at the image and draws an outline around each object.
2. The method keeps the objects that have at least 25 pixels.
3. The method computes the centre of each object.
4. A window of the configured size is placed around each centre.
5. The windows follow the same scoring and selection as in the classic engine.

A conceptual example
--------------------

An image shows 60 cells on a dark background.
The network outlines 60 shapes.
Four shapes are specks of 10 pixels and are dropped.
The method places 56 windows around the cell centres.
Many windows overlap because the cells lie close together.
The selection stage keeps the best five windows that do not overlap.

The algorithms
--------------

Model:
   ``vit_b_lm`` is the Segment Anything model [Kirillov2023]_ with a ViT-B backbone [Dosovitskiy2021]_ fine-tuned for light microscopy [Archit2025]_.
   micro-sam downloads the checkpoint on first use.

Mode ``ais`` (automatic instance segmentation):
   A decoder predicts three maps from the image embedding.
   The maps are the foreground probability and the normalised distance to the object centre and the normalised distance to the object boundary.
   The post-processing is a seeded watershed [Beucher1979]_ on the boundary-distance map.
   The seeds are connected components where the centre distance and the boundary distance are both below 0.5 inside the foreground.
   The foreground is the set with probability above 0.5.
   The distance maps are smoothed with a Gaussian of :math:`\sigma = 1.6`.
   These details were read from the source of ``torch_em`` and micro-sam in the project environment.
   RIS passes no ``generate_kwargs`` and the library defaults apply.

Device selection:
   ``torch.cuda.is_available`` does not detect a wheel without kernels for the compute capability of the GPU.
   RIS therefore runs a 1 by 1 matrix product on the GPU.
   When the product fails the model loads on the CPU.
   The result and the loaded model are cached per process.

Centroids:
   ``skimage.measure.regionprops`` gives the centroid of each instance with an area of 25 pixels or more.

.. math::

   (\bar r_m, \bar c_m) = \frac{1}{|\Omega_m|} \sum_{(r,c) \in \Omega_m} (r, c)

The model type and the mode and the minimum area are constants in the code.
The experiments of the thesis segmented each image as a whole in one pass without tiling and without fine-tuning of the model.
The thesis used micro-sam 1.8.14 and PyTorch 2.14.1.

If this method fails
--------------------

* Use ``ris-classic`` when the model is not installed or the checkpoint is not available.
* Use the ``device`` key ``cpu`` when the GPU fails.
* Use ``tile_shape`` and ``halo`` when the image exceeds the memory.
* Segment with another tool (for example Cellpose or StarDist) and select ROIs from the centroids in a custom script.

References
----------

[Kirillov2023]_ and [Dosovitskiy2021]_ and [Archit2025]_ and [Beucher1979]_.
[vanderWalt2014]_ for ``regionprops``.

Further reading and see also
----------------------------

* :doc:`centroid_window` and :doc:`grid_fallback`.
* The micro-sam documentation on automatic instance segmentation.
* :doc:`sliding_window` is the alternative engine.

Troubleshooting
---------------

* :ref:`P22 <pitfall-p22>` AI mode needs a checkpoint download and a usable device.
* :ref:`P23 <pitfall-p23>` AI mode multiplies model memory by the worker count.
* :ref:`P02 <pitfall-p02>` Two different noise floors.
* :ref:`P16 <pitfall-p16>` Errors are swallowed and the worker reports success.
