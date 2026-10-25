GLCM Haralick features
======================

Source: ``lib/auto_roi/calculate_glcm_contrast.py`` and ``calculate_glcm_energy.py`` and ``calculate_glcm_entropy.py`` and ``calculate_glcm_homogeneity.py``

Status: implemented and tested.
The entries in ``get_criteria_function`` are commented out.
No criterion name reaches these functions.

What is this method
-------------------

Four functions compute texture features from the grey-level co-occurrence matrix (GLCM) of a window.
The features are contrast and energy and entropy and homogeneity.

What is this method used for
----------------------------

The features describe how neighbouring pixels relate to each other.
They respond to texture and not only to the histogram.
Enabling them would add texture criteria to the engine.

How to use this method
----------------------

.. code-block:: python

   from lib.auto_roi.calculate_glcm_contrast import calculate_glcm_contrast
   value = calculate_glcm_contrast(window)

The window must have type ``uint8``.
To use a feature as a criterion a developer must remove the comment marks in ``get_criteria_function.py`` and import the function there.
The key ``glcm-homogenity`` contains a misspelling.

How to interpret the results
----------------------------

Each function returns the mean over four directions of one ``graycoprops`` value.

Contrast:
   Large for windows with strong differences between neighbours.

Energy:
   Large for windows with few repeated grey-level pairs.
   This quantity differs from the signal energy of :doc:`energy`.

Entropy:
   Large for windows with many different grey-level pairs.
   The logarithm is the natural logarithm.
   The unit is nats.
   The value differs from the base-2 entropy of :doc:`entropy`.

Homogeneity:
   Large for windows where neighbours have similar values.

The logic in simple terms
-------------------------

1. Look at every pair of neighbouring pixels.
2. Count how often each pair of grey values occurs.
3. Turn the counts into shares.
4. Summarise the shares with a formula for each feature.
5. Repeat for four directions and average.

A conceptual example
--------------------

A window shows smooth stripes.
Neighbouring pixels along a stripe have the same value.
The homogeneity is high.
A second window shows a checkerboard of black and white.
Neighbouring pixels always differ.
The contrast is high.

The algorithms
--------------

``skimage.feature.graycomatrix`` builds a symmetric matrix with 256 levels and distance 1 at the angles :math:`0` and :math:`\pi/4` and :math:`\pi/2` and :math:`3\pi/4` [Haralick1973]_.
``graycoprops`` normalises the matrix to a sum of 1 and computes the feature.
The code averages the four angle values.
A matrix with 256 levels is large.
The cost per window is high compared with the other criteria.

If this method fails
--------------------

* Reduce the number of levels (for example to 32) before the matrix when memory or time is too high.
  The code does not offer this option.
* Compute the features outside SARIS on the ROI crops from the original image when texture is the question.

References
----------

[Haralick1973]_ and [vanderWalt2014]_.

Further reading and see also
----------------------------

* :doc:`entropy` and :doc:`energy` and :doc:`contrast` for the histogram-based criteria.

Troubleshooting
---------------

* :ref:`P21 <pitfall-p21>` GLCM criteria are disabled and one key is misspelled.
* :ref:`P10 <pitfall-p10>` A GLCM name falls back to ``classic-contrast`` without a warning.
