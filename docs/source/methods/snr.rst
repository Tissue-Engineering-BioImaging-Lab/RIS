Signal-to-noise ratio criterion
===============================

Name in ``criteria``: ``signal-snr``

Source: ``lib/auto_roi/calculate_image_snr.py``

What is this method
-------------------

The criterion returns the square of the mean divided by the variance of a window.
It is a power ratio and not a value in decibel.

What is this method used for
----------------------------

The criterion ranks windows by how strongly the mean stands out against the spread of the pixels.
The ``cli.py`` interface and the Python API accept it.
The GUI does not list it.

How to use this method
----------------------

Set ``criteria`` to ``signal-snr`` and choose ``rank``.

.. code-block:: python

   from lib.auto_roi.calculate_image_snr import calculate_image_snr
   score = calculate_image_snr(window)   # float of 0 or more

The window must have type ``uint8``.

How to interpret the results
----------------------------

The value is 0 or larger.
A large value means a high mean and a small spread.
The decibel value is :math:`10 \log_{10}(\mathrm{SNR})`.

The method returns 0 when the standard deviation is 0.
A constant bright window therefore ranks as the worst window (see :ref:`P19 <pitfall-p19>`).
The prefilter of the classic engine tests the Rose SNR (window mean over the image noise) and not this criterion.

The score equals the inverse of the squared coefficient of variation.
It does not estimate the camera noise.
A window of biological structure has a large spread and a low score.

The logic in simple terms
-------------------------

1. Compute the average gray value.
2. Compute the spread around the average.
3. Divide the squared average by the squared spread.

A conceptual example
--------------------

Take a bright field with small fluctuations.
The average is large and the spread is small.
The ratio is large.
Take a dark field with the same fluctuations.
The average is small and the ratio is small.
Take a window with a cell on a black background.
The spread is large and the ratio is small.

The algorithms
--------------

.. math::

   \mathrm{SNR} = \frac{\mu_w^2}{\sigma_w^2}

The code computes ``mean(window)`` and ``std(window)`` with the NumPy defaults (``ddof=0``) and returns ``float(mean**2 / std**2)`` or 0.0 when ``std`` is 0.

The code comment in ``calculate_auto_roi.py`` states that the images of the lab database show a ratio near -2 dB.
This documentation does not verify that statement.

If this method fails
--------------------

* Estimate the camera noise from a dark frame or from a high-pass residual of the image outside RIS.
* Use ``classic-contrast`` when the spread is the property of interest.

References
----------

No dedicated reference.
The quantity is the inverse squared coefficient of variation.
The Rose criterion [Rose1948]_ concerns the noise-floor prefilter and not this criterion (see :doc:`noise_floor`).

Further reading and see also
----------------------------

* :doc:`contrast` and :doc:`energy` and :doc:`entropy`.
* :doc:`noise_floor` for the Rose SNR prefilter.

Troubleshooting
---------------

* :ref:`P19 <pitfall-p19>` SNR returns zero for constant windows.
* :ref:`P12 <pitfall-p12>` Criteria do not separate signal from noise.
* :ref:`P10 <pitfall-p10>` Unknown criterion falls back without a warning.
