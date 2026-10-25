FFT cross-correlation test
==========================

Source: ``lib/auto_roi/are_correlated_fft.py``

Status: implemented and tested.
No production code path calls it at this revision.

What is this method
-------------------

``are_correlated_fft`` computes the cross-correlation of two equal windows through the Fourier transform.
It returns ``True`` when the largest absolute value of the result is 0.3 or larger.

What is this method used for
----------------------------

The function can find windows that share content at a shift.
The maximum over all shifts replaces the single comparison of the Pearson test.

How to use this method
----------------------

.. code-block:: python

   from lib.auto_roi.are_correlated_fft import are_correlated_fft
   same = are_correlated_fft(window_a, window_b)

Both windows need the same shape and a non-zero standard deviation.

How to interpret the results
----------------------------

``True`` means that some shift gives a correlation of 0.3 or larger in absolute value.
The correlation is circular.
A shift moves pixels that leave one edge back in at the opposite edge.
The value at zero shift equals the Pearson coefficient.

The logic in simple terms
-------------------------

1. Give each window an average of zero and a spread of one.
2. Move one window over the other in every possible shift.
3. Measure the agreement at each shift.
4. Report the best agreement.

The Fourier transform does steps 2 and 3 in one operation.

A conceptual example
--------------------

Window A shows a bright spot at its left side.
Window B shows the same spot at its right side.
The Pearson test sees no agreement.
The FFT test finds the shift that moves the spot of B onto the spot of A and reports a high value.

The algorithms
--------------

.. math::

   R = \frac{1}{N}\, \mathcal{F}^{-1}\left\{\mathcal{F}\{\tilde w_1\} \cdot \overline{\mathcal{F}\{\tilde w_2\}}\right\}

The symbol :math:`\tilde w` is the window after subtraction of the mean and division by the standard deviation.
The code uses ``numpy.fft.fft2`` and ``ifft2`` [Cooley1965]_.
It takes the real part and divides by the pixel count and compares :math:`\max |R|` with 0.3.
Without zero padding the result is a circular correlation.

If this method fails
--------------------

* A constant window returns ``True`` (see :ref:`P20 <pitfall-p20>`).
* Pad both windows with zeros to twice their size when a linear correlation is needed.
* Use :doc:`pearson_correlation` for the comparison at zero shift.

References
----------

[Cooley1965]_

Further reading and see also
----------------------------

* :doc:`pearson_correlation` and :doc:`greedy_selection`.
* ``skimage.registration.phase_cross_correlation`` for shift estimation.

Troubleshooting
---------------

* :ref:`P20 <pitfall-p20>` Correlation tests return ``True`` for constant windows and the FFT version wraps around the window edges.
