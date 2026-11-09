Window geometry
===============

Source: ``lib/auto_roi/calculate_window_shape.py``

What is this method
-------------------

``calculate_window_shape`` converts two fractions into a window size in pixels and a grid step in pixels.
This step makes RIS scale-aware: the window size follows the image size.

What is this method used for
----------------------------

A fixed window size in pixels covers different fractions of images with different resolutions.
A fraction covers the same share of every image.
The method gives images of different size comparable ROIs.

How to use this method
----------------------

The user provides:

* ``window_scale`` :math:`s` between 0 and 1.
* ``jump_step`` :math:`j` between 0 and 1.

.. code-block:: python

   import numpy as np
   import lib
   image = np.zeros((1024, 1024), dtype=np.uint8)
   size, step = lib.auto_roi.calculate_window_shape(image, 0.25, 0.02)
   print(size, step)   # (256, 256) (5, 5)

How to interpret the results
----------------------------

``size`` holds the number of rows and the number of columns of the window.
Both numbers are equal because the window is a square.
A third entry appears when the array has channels.
``step`` holds the distance in pixels between two neighbouring grid positions along rows and along columns.

A small ``jump_step`` produces many candidates and a long run time.
A large ``jump_step`` produces few candidates and can miss the best window.

The logic in simple terms
-------------------------

1. Take the smallest of the image height and the image width.
2. Multiply it by the scale.
3. Round to a whole number. This is the side of the square window.
4. Multiply the side by the jump fraction to get the step.

A conceptual example
--------------------

An image is 1000 pixels high and 2000 pixels wide.
The scale is 0.1.
The smallest dimension is 1000 pixels.
The window is 100 pixels high and 100 pixels wide.
The step is 2 percent of the side.
The window moves 2 pixels vertically and 2 pixels horizontally.

The algorithms
--------------

.. math::

   h = b = \operatorname{round}\left(s \cdot \min(H, W)\right)

.. math::

   \Delta r = \Delta c = \operatorname{round}(j \cdot h)

Python rounds half to even.
The worked example in the code base: :math:`H = W = 1024` and :math:`s = 0.25` and :math:`j = 0.02` give :math:`h = b = 256` and :math:`\Delta r = \Delta c = 5`.

If this method fails
--------------------

The method raises ``AssertionError`` when :math:`\operatorname{round}(s \cdot \min(H, W)) = 0`.
The method returns a step of 0 when :math:`\operatorname{round}(j \cdot h) = 0`.
The grid generation then fails (see :ref:`P03 <pitfall-p03>`).
Alternatives:

* Raise ``window_scale`` so that the window has 25 pixels or more per side at ``jump_step`` 0.02.
* Raise ``jump_step`` so that the step is 1 pixel or more.
* Enlarge the image by resampling when the object of interest needs a window below 25 pixels.

References
----------

No external reference.
The method is arithmetic.

Further reading and see also
----------------------------

* :doc:`sliding_window` uses the size and the step.
* :doc:`ai_segmentation` uses the size for the window around each object.

Troubleshooting
---------------

* :ref:`P03 <pitfall-p03>` Zero grid step raises ``ZeroDivisionError``.
* :ref:`P11 <pitfall-p11>` GUI and CLI defaults differ from engine defaults.
