Window geometry
===============

Source: ``lib/auto_roi/calculate_window_shape.py``

What is this method
-------------------

``calculate_window_shape`` converts two fractions into a window size in pixels and a grid step in pixels.
This step makes SARIS scale-aware: the window size follows the image size.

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
A third entry appears when the array has channels.
``step`` holds the distance in pixels between two neighbouring grid positions along rows and along columns.

A small ``jump_step`` produces many candidates and a long run time.
A large ``jump_step`` produces few candidates and can miss the best window.

The logic in simple terms
-------------------------

1. Take the image height and multiply it by the scale.
2. Round to a whole number.
3. Do the same for the width.
4. Multiply each window side by the jump fraction to get the step.

A conceptual example
--------------------

An image is 1000 pixels high and 2000 pixels wide.
The scale is 0.1.
The window is 100 pixels high and 200 pixels wide.
The step is 2 percent of each side.
The window moves 2 pixels vertically and 4 pixels horizontally.
The window has the same shape as the image and not a square shape.

The algorithms
--------------

.. math::

   h = \operatorname{round}(s \cdot H) \qquad b = \operatorname{round}(s \cdot W)

.. math::

   \Delta r = \operatorname{round}(j \cdot h) \qquad \Delta c = \operatorname{round}(j \cdot b)

Python rounds half to even.
The worked example in the code base: :math:`H = W = 1024` and :math:`s = 0.25` and :math:`j = 0.02` give :math:`h = b = 256` and :math:`\Delta r = \Delta c = 5`.

If this method fails
--------------------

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
* :ref:`P04 <pitfall-p04>` Non-square images produce non-square windows.
* :ref:`P11 <pitfall-p11>` GUI and CLI defaults differ from engine defaults.
