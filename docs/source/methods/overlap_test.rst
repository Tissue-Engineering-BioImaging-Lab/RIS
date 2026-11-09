Overlap test
============

Source: ``lib/auto_roi/intercept.py``

What is this method
-------------------

``intercept`` decides whether two windows overlap.
It compares the distance between their top-left corners with a limit.

What is this method used for
----------------------------

The selection stage must return windows that do not share pixels.
Shared pixels would count the same signal twice in a downstream measurement.

How to use this method
----------------------

The user provides two corners and the window height.

.. code-block:: python

   from lib.auto_roi.intercept import intercept
   intercept((0, 0), (400, 0), 256)   # False (400 > 362)
   intercept((0, 0), (200, 100), 256) # True

How to interpret the results
----------------------------

``True`` means the windows overlap or lie too close.
``False`` means the windows are apart.

For square windows ``True`` is never wrong about a real overlap.
``True`` can also appear when the squares only touch (see :ref:`P18 <pitfall-p18>`).
For windows with unequal sides the test can return ``False`` for windows that overlap (see :ref:`P04 <pitfall-p04>`).

The logic in simple terms
-------------------------

1. Take the two corners.
2. Measure the straight-line distance between them.
3. Compare the distance with the window height times 1.414.
4. Report an overlap when the distance is smaller.

A conceptual example
--------------------

Think of two square stickers on a table.
Each sticker has a pin in its top-left corner.
If the pins are far apart the stickers cannot touch.
The method uses a safe distance that is larger than the sticker side.
Two stickers that sit side by side without a gap count as overlapping because the pins are closer than the safe distance.

The algorithms
--------------

.. math::

   \lVert p_1 - p_2 \rVert_2 < \sqrt{2}\, h

Two axis-aligned squares of side :math:`h` overlap if and only if :math:`\lVert p_1 - p_2 \rVert_\infty < h`.
For any vector :math:`\lVert v \rVert_2 \le \sqrt{2}\,\lVert v \rVert_\infty`.
An overlapping pair therefore always passes the test.
The test is conservative.
Offsets of :math:`(h, h/2)` have a distance of :math:`1.118\,h` and are flagged although the squares only touch.

The exact rectangle test is :math:`|r_1 - r_2| < h \wedge |c_1 - c_2| < b`.
This test is a recommendation of the project analysis.
The code does not implement it.

If this method fails
--------------------

* Expect fewer ROIs than the geometry allows when the image is small.
  Lower ``window_scale``.
* Crop the image to a square when the windows are non-square.
* Use the exact rectangle test in a fork of ``intercept.py`` when the maximum number of ROIs matters.

References
----------

No external reference.
The test follows from the geometry of squares.
The suppression idea belongs to non-maximum suppression [Neubeck2006]_.

Further reading and see also
----------------------------

* :doc:`greedy_selection` calls this test.
* :doc:`grid_fallback` calls this test for every grid position.

Troubleshooting
---------------

* :ref:`P18 <pitfall-p18>` The test rejects windows that only touch.
* :ref:`P04 <pitfall-p04>` Non-square images produce non-square windows.
* :ref:`P14 <pitfall-p14>` ``number_samples`` is an upper bound.
