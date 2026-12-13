Noise-floor prefilter
=====================

Source: ``lib/auto_roi/window_noise_criteria.py`` and ``lib/auto_roi/is_window_above_noise_floor.py``

What is this method
-------------------

The prefilter rejects candidate windows that fail a signal-to-noise test.
Two versions exist.
The vectorised version belongs to ``ris-classic``.
It applies the signal-to-noise ratio (SNR) rule of the Rose criterion [Rose1948]_ to every grid window at once.
A window is discarded when its SNR is below 5.
The scalar version belongs to ``ris-ai-mode`` and to the grid fallback.
It rejects a window whose standard deviation is below 0.2 gray levels.

What is this method used for
----------------------------

The classic engine removes background-dominated regions before the scoring step.
The Rose criterion states that a feature is detectable when its SNR reaches 5 [Burgess1999]_ [Cherry2003]_ [Bushberg2020]_.
The thesis reports that moderate variations of the SNR threshold did not substantially alter the ranking of the high-scoring regions.
The AI engine does not use the Rose test.
The segmentation replaces the sliding-window search and the SNR filter.
The AI engine discards only windows with a gray-value standard deviation below 0.2 gray levels as background.

How to use this method
----------------------

The prefilter runs inside the engines.
The interfaces do not expose the thresholds.
The engine function ``calculate_auto_roi`` reads the optional key ``rose_factor`` from the parameter dictionary.
The default is 5.0.
The value is written to the JSON metadata as ``rose-factor``.
A developer can call the functions.

.. code-block:: python

   import numpy as np
   from lib.auto_roi.window_noise_criteria import window_rose_criteria
   from lib.auto_roi.is_window_above_noise_floor import is_window_above_noise_floor

   rows = np.arange(0, 100, 10)
   cols = np.arange(0, 100, 10)
   mask = window_rose_criteria(image, rows, cols, 32, 32)    # bool, shape (10, 10)
   ok = is_window_above_noise_floor(image[0:32, 0:32])       # single bool

How to interpret the results
----------------------------

The vectorised version returns a Boolean array with one entry per grid position.
``True`` keeps the position.
The scalar version returns one Boolean.

The vectorised version keeps a window when its SNR is 5 or more.
The scalar version keeps a window when the standard deviation of the raw 8-bit values is 0.2 or more.
The two tests measure different quantities (see :ref:`P02 <pitfall-p02>`).

The logic in simple terms
-------------------------

The vectorised version divides the mean of each window by an estimate of the noise of the image.
A window whose mean lies below 5 times the noise estimate is thrown away.
The noise estimate comes from the whole image and is computed once (see :ref:`P01 <pitfall-p01>`).

The scalar version measures how much the pixel values in a window differ from their average.
A window where all pixels have the same value gets a spread of zero.
The method throws that window away.

To avoid recomputing the average for every overlapping window the vectorised version builds a table once.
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
The Rose test uses the mean.
The energy and contrast scores of the classic engine use the mean of the squares and the spread.

The algorithms
--------------

The vectorised version estimates the noise standard deviation :math:`\sigma_n` of the image once with the Laplacian estimator of Immerkaer (1996), as named in the code.
The estimator convolves the image with the mask :math:`\left[\begin{smallmatrix} 1 & -2 & 1 \\ -2 & 4 & -2 \\ 1 & -2 & 1 \end{smallmatrix}\right]` and sums the absolute response:

.. math::

   \sigma_n = \sqrt{\frac{\pi}{2}} \, \frac{1}{6 (W-2)(H-2)} \sum \left| I * M \right|

A window passes when

.. math::

   \mathrm{SNR}_w = \frac{\mu_w}{\sigma_n} \ge 5

When :math:`\sigma_n = 0` a window passes when its mean is above 0.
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

The code comment of ``window_noise_criteria.py`` cites the Rose criterion [Rose1948]_ and gives the threshold 5.
The thesis chapter on RIS states the same threshold and cites [Burgess1999]_ and [Cherry2003]_ and [Bushberg2020]_.

If this method fails
--------------------

* Every window rejected: the image has no window with an SNR of 5 or more.
  The engine then raises ``AssertionError`` (see :ref:`P13 <pitfall-p13>`).
  Check the acquisition settings and the intensity range of the file.
* Background windows accepted: the image noise estimate is high or the background mean is high (see :ref:`P01 <pitfall-p01>`).
  Subtract the background in FIJI/ImageJ before loading the image or inspect the location plot.

References
----------

[Crow1984]_ and [Viola2001]_ for the summed-area table.
[Rose1948]_ and [Burgess1999]_ and [Cherry2003]_ and [Bushberg2020]_ for the Rose criterion.

Further reading and see also
----------------------------

* :doc:`sliding_window` calls the vectorised version.
* :doc:`grid_fallback` and :doc:`ai_segmentation` call the scalar version.
* :doc:`contrast` measures the same quantity as the scalar filter.

Troubleshooting
---------------

* :ref:`P01 <pitfall-p01>` The threshold applies to the wrong scale.
* :ref:`P02 <pitfall-p02>` Two different noise floors.
* :ref:`P13 <pitfall-p13>` Images without a passing window fail with an assertion.
