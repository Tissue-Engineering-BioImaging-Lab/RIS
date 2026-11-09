Percentile normalisation for export
===================================

Source: ``lib/image_process/normalize_to_uint8.py`` and ``lib/image_process/save_segmented_masks.py``

What is this method
-------------------

The method stretches the grey values of one ROI between two percentiles and writes the ROI as TIFF and PNG files.

What is this method used for
----------------------------

The ROI crops serve visual inspection.
The stretch makes dim ROIs visible.

How to use this method
----------------------

The engine calls the method for every selected ROI.
A developer can call the function.

.. code-block:: python

   from lib.image_process.normalize_to_uint8 import normalize_to_uint8
   crop8 = normalize_to_uint8(window, low_pct=0, high_pct=99)

The export in ``save_segmented_masks`` uses the percentiles 0 and 99.
The default arguments of the function are 1 and 99.

How to interpret the results
----------------------------

The crops are for inspection only.
Each crop uses its own percentiles.
The same grey value means different intensities in different crops.
The maximum output value is 254.
The brightest percent of the pixels saturates at 254.

Use the CSV coordinates to measure on the original image.

The logic in simple terms
-------------------------

1. Find the grey value below which the lowest part of the pixels lies.
2. Find the grey value below which 99 percent of the pixels lie.
3. Map the first value to black and the second value to white.
4. Clip everything outside.

A conceptual example
--------------------

ROI A has grey values between 10 and 40.
ROI B has grey values between 100 and 200.
After the stretch both crops use the full black-to-white range.
The two crops look equally bright although ROI B is brighter than ROI A in the source image.

The algorithms
--------------

.. math::

   y = \left\lfloor 254 \cdot \operatorname{clip}\left(\frac{x - P_\ell}{P_u - P_\ell},\ 0,\ 1\right) \right\rfloor

The symbols :math:`P_\ell` and :math:`P_u` are the lower and upper percentiles of the window.
``numpy.percentile`` uses linear interpolation [Harris2020]_.
When :math:`P_u = P_\ell` the window is only clipped.
The export writes TIFF with ``tifffile`` and PNG with ``matplotlib.pyplot.imsave`` and the grey colour map.

If this method fails
--------------------

* Crop the ROI from the original image with the CSV coordinates when raw intensities are needed.
* Use a fixed display range for all crops in FIJI/ImageJ when crops must be compared.

References
----------

[Harris2020]_

Further reading and see also
----------------------------

* :doc:`outputs`.

Troubleshooting
---------------

* :ref:`P08 <pitfall-p08>` Each exported crop has its own intensity scale.
* :ref:`P09 <pitfall-p09>` The same ROI carries two rank numbers.
