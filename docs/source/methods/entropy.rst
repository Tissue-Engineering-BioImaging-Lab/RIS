Signal entropy criterion
========================

Name in ``criteria``: ``signal-entropy``

Source: ``lib/auto_roi/calculate_image_entropy.py``

What is this method
-------------------

The criterion returns the Shannon entropy of the gray-value histogram of a window.
The unit is bits.

What is this method used for
----------------------------

The criterion ranks windows by the number of different gray levels and by how evenly the pixels spread over them.
It does not depend on where the pixels sit inside the window.
The thesis reports that ``highest`` selects heterogeneous and structurally complex regions such as mitochondrial networks and chromatin.
Window scales of 4% to 8% of the image side gave this result.

How to use this method
----------------------

Set ``criteria`` to ``signal-entropy`` and choose ``rank``.

.. code-block:: python

   from lib.auto_roi.calculate_image_entropy import calculate_image_entropy
   score = calculate_image_entropy(window)   # float between 0 and 8

The window must have type ``uint8``.

How to interpret the results
----------------------------

The value lies between 0 and 8 bits.
The value 0 means one gray level only.
The value 8 means all 256 gray levels with equal counts.
Uniform random noise comes close to 8 (7.96 bits for a 64 by 64 window in the executed test).

The score ignores the arrangement of the pixels.
A window with a sharp black and white border has 1 bit.
A window of noise has about 8 bits (see :ref:`P12 <pitfall-p12>`).
A 12-bit image stored in 16 bits reaches at most 4 bits (see :ref:`P05 <pitfall-p05>`).

The logic in simple terms
-------------------------

1. Count how many pixels have each gray level.
2. Turn each count into a share of the window.
3. Measure how surprising a randomly drawn pixel is.
4. Average the surprise over all gray levels.

A conceptual example
--------------------

A window is all black except for one white pixel.
A random pixel is almost always black and not surprising.
The entropy is near zero.
A second window has pixels of every gray level in equal numbers.
Every draw is as surprising as it can be and the entropy is the maximum.

The algorithms
--------------

.. math::

   H_w = -\sum_{k:\, p_k > 0} p_k \log_2 p_k
   \qquad
   p_k = \frac{n_k}{N}

The symbol :math:`n_k` is the number of pixels with value :math:`k` and :math:`k \in \{0, \dots, 255\}` [Shannon1948]_.
The histogram comes from ``numpy.bincount`` on the integer values with ``minlength = 256``.
Each gray level has its own bin.
A float histogram of 256 bins on the range 0 to 1 does not align with the 256 values :math:`k/255`.
The integer histogram avoids that misalignment.

If this method fails
--------------------

* Use ``classic-contrast`` when the spread matters more than the number of levels.
* Rescale 12-bit data to the full 16-bit range before loading.
* Compute a texture entropy from the gray-level co-occurrence matrix outside the pipeline (see :doc:`glcm`) when the arrangement of the pixels matters.

References
----------

[Shannon1948]_

Further reading and see also
----------------------------

* :doc:`contrast` and :doc:`energy` and :doc:`snr`.
* :doc:`glcm` for the entropy of the co-occurrence matrix.
  It uses the natural logarithm and not base 2.

Troubleshooting
---------------

* :ref:`P12 <pitfall-p12>` Criteria do not separate signal from noise.
* :ref:`P05 <pitfall-p05>` 12-bit data collapses to 16 gray levels.
