Classic contrast criterion
==========================

Name in ``criteria``: ``classic-contrast``

Source: ``lib/auto_roi/calculate_contrast_classic.py``

What is this method
-------------------

The criterion returns the root-mean-square (RMS) contrast of a window.
It is the population standard deviation of the gray values divided by 255.

What is this method used for
----------------------------

The criterion ranks windows by the spread of their intensities.
With ``highest`` the selection prefers windows with large intensity differences.
With ``lowest`` the selection prefers the flattest windows that passed the prefilter.
It is the default criterion of the engine and the fallback for unknown names.
The thesis reports that ``highest`` selects boundary-rich and filamentous regions such as actin.
Window scales of 4% to 8% of the image side gave this result.
The thesis reports that ``lowest`` selects homogeneous regions.
Window scales of 8% to 16% gave this result.

How to use this method
----------------------

Set ``criteria`` to ``classic-contrast`` and choose ``rank``.

.. code-block:: python

   from lib.auto_roi.calculate_contrast_classic import calculate_contrast_classic
   score = calculate_contrast_classic(window)   # float between 0 and 0.5

The window must have type ``uint8``.

How to interpret the results
----------------------------

The value lies between 0 and 0.5.
The value 0 means a constant window.
The value 0.5 is reached by a window with half of the pixels at 0 and half at 255.
The value does not depend on the mean intensity.
A dim window and a bright window with the same spread have the same score.

The criterion measures spread and not structure.
Random noise has a high score (see :ref:`P12 <pitfall-p12>`).

The logic in simple terms
-------------------------

1. Compute the average gray value of the window.
2. Measure how far each pixel lies from that average.
3. Combine the distances into one typical distance.
4. Divide by 255 so that the number does not depend on the bit depth of 8-bit images.

A conceptual example
--------------------

A window shows a dark background with one bright cell.
Most pixels lie near the average and a few lie far from it.
The typical distance is moderate.
A second window shows a uniform gray field.
All pixels lie at the average and the typical distance is zero.
A third window shows a sharp border between black and white.
Every pixel lies far from the average and the typical distance is the largest possible.

The algorithms
--------------

.. math::

   C_{\mathrm{RMS}} = \frac{1}{255}
   \sqrt{\frac{1}{N} \sum_{i=1}^{N} (x_i - \mu_w)^2}

This is the RMS contrast of [Peli1990]_ applied to intensities scaled to the range 0 to 1.
The code divides the standard deviation of the raw window by 255.
The identity :math:`\operatorname{std}(x/255) = \operatorname{std}(x)/255` makes the two forms equal.
The code avoids a floating-point copy of the window.
NumPy accumulates in ``float32``.

If this method fails
--------------------

* Use ``signal-entropy`` when the number of different gray levels matters more than their spread.
* Use ``signal-energy`` when brightness is the property of interest.
* Use ``rank = random`` when no criterion fits.
* Compute the Michelson contrast or a local-variance measure outside RIS and select ROIs from the CSV.

References
----------

[Peli1990]_

Further reading and see also
----------------------------

* :doc:`energy` and :doc:`entropy` and :doc:`snr` are the other criteria.
* :doc:`noise_floor` thresholds the same quantity.
* ``numpy.std`` in the NumPy documentation.

Troubleshooting
---------------

* :ref:`P10 <pitfall-p10>` Unknown criterion falls back to this criterion without a warning.
* :ref:`P12 <pitfall-p12>` Criteria do not separate signal from noise.
* :ref:`P05 <pitfall-p05>` 12-bit data collapses to 16 gray levels.
