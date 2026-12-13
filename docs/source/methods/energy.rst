Signal energy criterion
=======================

Name in ``criteria``: ``signal-energy``

Source: ``lib/auto_roi/calculate_image_energy.py``

What is this method
-------------------

The criterion returns the mean power of the signal in a window.
It is the mean of the squared gray values after division by 255.

What is this method used for
----------------------------

The criterion ranks windows by their brightness and their spread together.
It suits questions where the signal level is the property of interest.
The thesis reports that energy selects compact high-intensity domains such as nuclei and single cells.
Window scales of 8% to 32% of the image side gave this result.
The README names it as the recommended default of the GUI.

How to use this method
----------------------

Set ``criteria`` to ``signal-energy`` and choose ``rank``.

.. code-block:: python

   from lib.auto_roi.calculate_image_energy import calculate_image_energy
   score = calculate_image_energy(window)   # float between 0 and 1

The window must have type ``uint8``.

How to interpret the results
----------------------------

The value lies between 0 and 1.
The value 0 means an all-black window.
The value 1 means an all-white window.
The score grows with the mean intensity and with the spread.

With ``highest`` the selection prefers bright windows.
With ``lowest`` the selection prefers dark windows that passed the prefilter.

The logic in simple terms
-------------------------

1. Scale each pixel to the range 0 to 1.
2. Square each pixel so that bright pixels count more.
3. Average the squares.

A conceptual example
--------------------

Take two windows with the same spread.
One lies on a dim background and the other on a bright background.
The bright window has the higher energy.
Energy therefore rewards bright regions even when they carry no more detail.

The algorithms
--------------

.. math::

   E = \frac{1}{N} \sum_{i=1}^{N} \left(\frac{x_i}{255}\right)^2
     = \frac{1}{255^2 N} \sum_{i=1}^{N} x_i^2

In normalised units :math:`E = \mu^2 + \sigma^2`.
The window converts to ``float32`` before squaring.
The division by :math:`255^2` happens once on the mean.

If this method fails
--------------------

* Use ``classic-contrast`` when the spread matters and the mean does not.
* Subtract the background before loading the image when a bright background dominates the score.
* Use ``signal-entropy`` for the number of gray levels.

References
----------

No dedicated reference.
The quantity is the mean squared signal.
It was not matched to a published definition for this documentation.

Further reading and see also
----------------------------

* :doc:`contrast` and :doc:`entropy` and :doc:`snr`.
* :doc:`glcm` defines a different quantity that is also named energy.
  The GLCM energy is the sum of squared co-occurrence probabilities.

Troubleshooting
---------------

* :ref:`P27 <pitfall-p27>` Energy depends on brightness.
* :ref:`P12 <pitfall-p12>` Criteria do not separate signal from noise.
* :ref:`P05 <pitfall-p05>` 12-bit data collapses to 16 gray levels.
