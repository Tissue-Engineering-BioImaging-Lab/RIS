Pearson correlation test
========================

Source: ``lib/auto_roi/are_correlated_pearson.py``

Status: implemented and tested.
No production code path calls it at this revision.

What is this method
-------------------

``are_correlated_pearson`` compares two windows of equal size.
It returns ``True`` when the absolute Pearson correlation coefficient is 0.3 or larger.

What is this method used for
----------------------------

The function can find windows with redundant content.
The name ``remove_correlated_roi`` suggests that the pipeline does this.
The pipeline removes overlapping windows only (see :doc:`greedy_selection`).

How to use this method
----------------------

.. code-block:: python

   from lib.auto_roi.are_correlated_pearson import are_correlated_pearson
   same = are_correlated_pearson(window_a.astype(float), window_b.astype(float))

Both windows need the same shape and a non-zero standard deviation.

How to interpret the results
----------------------------

``True`` means :math:`|\rho| \ge 0.3`.
``False`` means :math:`|\rho| < 0.3`.
The coefficient measures linear agreement between the pixel values at the same positions.
It does not detect similar content at shifted positions.

The logic in simple terms
-------------------------

1. Lay the two windows over each other.
2. Check if bright pixels in one window meet bright pixels in the other.
3. Check if dark pixels meet dark pixels.
4. Summarise the agreement as a number between -1 and 1.

A conceptual example
--------------------

Two windows show the same smooth gradient from dark to bright.
The agreement is close to 1.
A third window shows random noise.
Its agreement with the first window is close to 0.

The algorithms
--------------

.. math::

   \rho = \frac{\sum (x_i - \bar x)(y_i - \bar y)}
   {\sqrt{\sum (x_i - \bar x)^2}\ \sqrt{\sum (y_i - \bar y)^2}}

The code calls ``skimage.measure.pearson_corr_coeff`` [Pearson1895]_ and ignores the p-value.

If this method fails
--------------------

* A constant window returns ``True`` because the coefficient is not a number (see :ref:`P20 <pitfall-p20>`).
  Test the standard deviation before the call.
* Use :doc:`fft_correlation` when a shift between the windows is possible.

References
----------

[Pearson1895]_ and [vanderWalt2014]_.

Further reading and see also
----------------------------

* :doc:`fft_correlation` and :doc:`greedy_selection`.

Troubleshooting
---------------

* :ref:`P20 <pitfall-p20>` Correlation tests return ``True`` for constant windows.
