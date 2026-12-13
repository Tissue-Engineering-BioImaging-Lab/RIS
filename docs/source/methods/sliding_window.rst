Sliding-window candidate generation
===================================

Source: ``lib/auto_roi/calculate_auto_roi.py``

What is this method
-------------------

The classic engine slides a window of fixed size over the image in steps.
Each position is a candidate ROI.
Positions that pass the noise-floor prefilter (the Rose criterion with an SNR threshold of 5) receive a score.

What is this method used for
----------------------------

The method searches the whole image without a model of the content.
It needs no training data and no network access.
It gives the same candidates for the same parameters.

How to use this method
----------------------

The user provides an 8-bit image and the parameter dictionary.

.. code-block:: python

   rois = lib.auto_roi.calculate_auto_roi(
     image,
     {"criteria": "signal-entropy", "window_scale": 0.2,
      "jump_step": 0.05, "number_samples": 5, "rank": "highest"},
     "results/sample.tif",
   )

The function also writes the output files listed in :doc:`/usage`.

How to interpret the results
----------------------------

The return value is a dictionary.
Each key is ``(row, column)`` of the top-left corner of a window.
Each value is the list ``[score, window]``.
The window is a view of the image and not a copy.
The dictionary holds at most ``number_samples`` entries.

The logic in simple terms
-------------------------

1. Compute the window size and step.
2. List every allowed top-left corner on the grid.
3. Remove corners whose window has an SNR below 5.
4. Score each remaining window.
5. Keep the best windows that do not overlap.

A conceptual example
--------------------

Picture a transparent frame lying on a photograph.
The frame moves a few pixels to the right and stops.
At each stop the method asks if the picture inside is bright enough compared with the noise of the image.
If it is not bright enough the method skips the stop.
If it is bright enough the method writes down a score for the stop.
At the end of the row the frame goes back to the left and one step down.
After the last row the method has a list of stops with scores.

The algorithms
--------------

``skimage.util.view_as_windows`` returns a view with shape :math:`(H-h+1) \times (W-b+1) \times h \times b`.
The view shares memory with the image.
No pixel data is copied.

The grid keeps every :math:`\Delta r`-th row start and every :math:`\Delta c`-th column start:

.. math::

   \mathcal{R} = \{0, \Delta r, 2\Delta r, \dots\} \cap [0, H-h]
   \qquad
   \mathcal{C} = \{0, \Delta c, 2\Delta c, \dots\} \cap [0, W-b]

The number of candidates is :math:`|\mathcal{R}| \cdot |\mathcal{C}|`.
A 1024 by 1024 image with :math:`s = 0.25` and :math:`j = 0.02` has :math:`154 \times 154 = 23\,716` candidates.

The prefilter (:doc:`noise_floor`) selects the positions.
The criterion function (:doc:`contrast` and :doc:`energy` and :doc:`entropy` and :doc:`snr`) scores them.
:doc:`greedy_selection` keeps the final windows.

If this method fails
--------------------

* Use ``ris-ai-mode`` when the objects of interest are sparse and the grid places windows on background.
* Raise ``jump_step`` to reduce run time.
* Use ``rank = random`` when no criterion fits the question.
* Select ROIs by hand in FIJI/ImageJ when the experiment needs a defined anatomical region.

References
----------

[vanderWalt2014]_ for ``view_as_windows``.

Further reading and see also
----------------------------

* :doc:`window_shape` and :doc:`noise_floor` and :doc:`greedy_selection`.
* :doc:`ai_segmentation` is the alternative engine.

Troubleshooting
---------------

* :ref:`P01 <pitfall-p01>` The prefilter threshold has the wrong scale.
* :ref:`P03 <pitfall-p03>` Zero grid step.
* :ref:`P04 <pitfall-p04>` Non-square windows.
* :ref:`P13 <pitfall-p13>` Images without a passing window fail with an assertion.
* :ref:`P14 <pitfall-p14>` ``number_samples`` is an upper bound.
* :ref:`P16 <pitfall-p16>` Errors are swallowed by the wrapper.
