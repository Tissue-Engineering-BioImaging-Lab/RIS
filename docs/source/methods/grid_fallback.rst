Grid fallback with relaxation
=============================

Source: ``lib/ai_mode/fill_remaining_rois.py`` and ``_worst_ranked_keys_first`` in ``lib/ai_mode/calculate_sam_auto_roi.py``

What is this method
-------------------

The fallback completes the ROI list of the AI engine.
It searches the classic grid for windows that do not overlap the windows already chosen.
When the grid cannot supply enough windows the method removes the worst segmentation pick and tries again.

What is this method used for
----------------------------

Segmentation can give fewer separate objects than ``number_samples``.
The code comment records one measured case where 63 instances reduced to 3 non-overlapping picks.
The fallback aims to return the requested number of ROIs.

How to use this method
----------------------

The user does nothing.
The AI engine calls the fallback when the count falls short.
The metadata field ``rois-from-grid-fallback`` shows how many ROIs came from the grid.

How to interpret the results
----------------------------

ROIs from the grid have no connection to an object.
They are the best windows of the free image area under the chosen criterion.
A low value of ``rois-from-segmentation`` together with a high value of ``rois-from-grid-fallback`` means the result approaches a classic search.
After the relaxation removes every segmentation pick the result equals a classic grid search with the scalar noise floor.

The logic in simple terms
-------------------------

1. Count the ROIs found from objects.
2. If the count is below the request look at the grid positions that do not touch the chosen windows.
3. Score the free windows and keep the best ones.
4. If the count is still short remove the worst object window and repeat step 2.

A conceptual example
--------------------

The request is 5 ROIs.
The objects give 3 windows.
Their exclusion zones leave room for one extra window on the grid.
The total is 4.
The method removes the object window with the worst score.
The freed zone gives room for two more grid windows.
The total is 5 and the method stops.

The algorithms
--------------

.. code-block:: text

   drop_order <- segmentation picks ordered worst score first
   while |rois| < K:
       new <- grid_search(exclude every position that intercepts rois)
       if |rois| + |new| >= K or drop_order is empty:
           rois <- rois + new ; stop
       remove drop_order[0] from rois

The worst score is the lowest score for ``highest`` and the highest score for ``lowest``.
For ``random`` the insertion order applies.

The grid search builds the grid of :doc:`sliding_window`.
It drops positions that overlap a chosen ROI (:doc:`overlap_test`).
It applies the scalar noise test (:doc:`noise_floor`).
It scores the survivors and selects with :doc:`greedy_selection`.

The loop over grid positions is a Python loop.
The loop calls the overlap test once per chosen ROI at each position.

If this method fails
--------------------

* The method stops with fewer than :math:`K` ROIs when the grid cannot supply them.
  Lower ``window_scale``.
* The method raises ``AssertionError`` when no ROI survives at all.
* Use ``saris-classic`` when the run time of the fallback is too long.

References
----------

No external reference.
The relaxation loop is a design of this project.

Further reading and see also
----------------------------

* :doc:`ai_segmentation` and :doc:`greedy_selection`.

Troubleshooting
---------------

* :ref:`P24 <pitfall-p24>` The fallback runs a Python loop over the grid.
* :ref:`P03 <pitfall-p03>` Zero grid step.
* :ref:`P14 <pitfall-p14>` ``number_samples`` is an upper bound.
* :ref:`P02 <pitfall-p02>` Two different noise floors.
