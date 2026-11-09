Centroid to window conversion
=============================

Source: ``lib/ai_mode/calculate_roi_from_centroid.py`` and ``lib/ai_mode/calculate_segment_centroids.py``

What is this method
-------------------

``calculate_roi_from_centroid`` converts the centre of an object into the top-left corner of a window.
The window stays inside the image.

What is this method used for
----------------------------

The scoring and selection stages work with top-left corners.
The segmentation stage gives centres.
The method links the two.

How to use this method
----------------------

The user provides a centroid and the window size and the image shape.

.. code-block:: python

   from lib.ai_mode.calculate_roi_from_centroid import calculate_roi_from_centroid
   row, col = calculate_roi_from_centroid((10.0, 500.0), (256, 256), (1024, 1024))
   # (0, 372)

How to interpret the results
----------------------------

The window is centred on the object when the object lies at least half a window away from every border.
Near a border the corner is clipped.
The object then lies off-centre inside the window.
Two centroids that map to the same corner give one candidate.
The first one stays.

The logic in simple terms
-------------------------

1. Go half a window up and half a window left from the centre of the object.
2. Round to whole pixels.
3. If the corner lies outside the image move it back to the nearest valid position.

A conceptual example
--------------------

An object sits near the left edge of the image.
A window centred on the object would stick out of the image by 40 pixels.
The method slides the window 40 pixels to the right.
The object now sits 40 pixels left of the window centre.

The algorithms
--------------

.. math::

   r = \operatorname{clip}\left(\operatorname{round}(\bar r - h/2),\ 0,\ H - h\right)
   \qquad
   c = \operatorname{clip}\left(\operatorname{round}(\bar c - b/2),\ 0,\ W - b\right)

Python rounds half to even.
The centroid extraction drops instances below 25 pixels with ``regionprops`` (see :doc:`ai_segmentation`).

If this method fails
--------------------

* Use the classic engine when objects lie mostly at the border.

References
----------

[vanderWalt2014]_ for ``regionprops``.

Further reading and see also
----------------------------

* :doc:`ai_segmentation` and :doc:`window_shape`.

Troubleshooting
---------------

* :ref:`P04 <pitfall-p04>` Non-square images produce non-square windows.
* :ref:`P02 <pitfall-p02>` Two different noise floors.
