Noise-floor prefilter
=====================

Source: ``lib/auto_roi/window_noise_criteria.py`` and ``lib/auto_roi/is_window_above_noise_floor.py``

What is this method
-------------------

The prefilter rejects windows whose standard deviation lies below a threshold.
Two versions exist.
The vectorised version tests every grid window at once.
The scalar version tests one window.

What is this method used for
----------------------------

A window with no variation carries no information for any criterion.
Some criteria divide by the standard deviation.
The prefilter removes these windows before the scoring step.

How to use this method
----------------------

The prefilter runs inside the engines.
The user cannot change the thresholds from the interfaces.
A developer can call the functions.

.. code-block:: python

   import numpy as np
   from lib.auto_roi.window_noise_criteria import window_noise_criteria
   from lib.auto_roi.is_window_above_noise_floor import is_window_above_noise_floor

   rows = np.arange(0, 100, 10)
   cols = np.arange(0, 100, 10)
   mask = window_noise_criteria(image, rows, cols, 32, 32)   # bool, shape (10, 10)
   ok = is_window_above_noise_floor(image[0:32, 0:32])       # single bool

How to interpret the results
----------------------------

The vectorised version returns a Boolean array with one entry per grid position.
``True`` keeps the position.
The scalar version returns one Boolean.

The thresholds are 0.015 for the vectorised version and 0.2 for the scalar version.
Both thresholds apply to the standard deviation of the raw 8-bit values.
A threshold of 0.015 removes only constant or almost constant windows (see :ref:`P01 <pitfall-p01>`).

The logic in simple terms
-------------------------

The method measures how much the pixel values in a window differ from their average.
A window where all pixels have the same value gets a spread of zero.
The method throws that window away.

To avoid recomputing the average for every overlapping window the method builds a table once.
Each entry of the table holds the sum of all pixels above and to the left of it.
The sum of any window then follows from four table entries.

A conceptual example
--------------------

Imagine a running total along every row and then a running total down every column.
To know the total of a rectangle you take the total at its lower-right corner.
You subtract the totals at the upper-right and lower-left corners.
You add back the total at the upper-left corner because you subtracted it twice.
The method does this for the pixel values and for their squares.
From these two totals it gets the mean and the spread of each window without visiting the pixels of the window again.

The algorithms
--------------

The summed-area table [Crow1984]_ (also named integral image [Viola2001]_) of the image and of its square are built with two cumulative sums.
A zero row and a zero column pad the tables.

.. math::

   S(r, c) = \sum_{r' < r} \sum_{c' < c} I(r', c')
   \qquad
   Q(r, c) = \sum_{r' < r} \sum_{c' < c} I(r', c')^2

.. math::

   \Sigma_w = S(r+h, c+b) - S(r, c+b) - S(r+h, c) + S(r, c)

The same formula with :math:`Q` gives :math:`\Sigma^2_w`.

.. math::

   \mu_w = \frac{\Sigma_w}{N}
   \qquad
   \sigma_w = \sqrt{\max\left(\frac{\Sigma^2_w}{N} - \mu_w^2,\ 0\right)}

The tables use ``int64``.
For ``uint8`` input the integer sums are exact.
The maximum clamp removes negative variance caused by floating-point cancellation.

The cost is :math:`O(HW + |\mathcal{R}||\mathcal{C}|)`.
A per-window ``numpy.std`` costs :math:`O(|\mathcal{R}||\mathcal{C}| \cdot hb)`.

The scalar version computes ``numpy.std(window, ddof=0, dtype=float32) >= 0.2``.

The code comment cites the Rose criterion [Rose1948]_ and a value of 4.
The cited paper reports a value near 5 for the human observer.

If this method fails
--------------------

* Every window rejected: the image is uniform or saturated.
  The engine then raises ``IndexError`` (see :ref:`P13 <pitfall-p13>`).
  Check the acquisition settings and the intensity range of the file.
* Too many windows accepted: the threshold is too low for the noise of the camera (see :ref:`P01 <pitfall-p01>`).
  Subtract the background in FIJI/ImageJ before loading the image or inspect the location plot.

References
----------

[Crow1984]_ and [Viola2001]_ for the summed-area table.
[Rose1948]_ for the Rose criterion cited in the code.

Further reading and see also
----------------------------

* :doc:`sliding_window` calls the vectorised version.
* :doc:`grid_fallback` and :doc:`ai_segmentation` call the scalar version.
* :doc:`contrast` measures the same quantity as the filter.

Troubleshooting
---------------

* :ref:`P01 <pitfall-p01>` The threshold applies to the wrong scale.
* :ref:`P02 <pitfall-p02>` Two different noise floors.
* :ref:`P13 <pitfall-p13>` Uniform images fail with an uninformative message.
