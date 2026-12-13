Overview
========

What RIS does
---------------

An experiment often produces many images.
A measurement needs one or a few regions from each image.
Choosing those regions by hand introduces variation between operators.
RIS replaces the manual choice with a repeatable rule.
The rule is a ranking of candidate windows by an interpretable statistical descriptor.
It needs no annotated training data and no model training.
RIS complements segmentation and does not replace it.

The rule has four parts:

1. Define the window size as a fraction of the image size.
2. Generate candidate windows.
3. Score each candidate with one criterion.
4. Keep the best candidates that do not overlap.

Two engines generate the candidates.

``ris-classic``
   Candidates come from a regular grid of window positions that covers the whole image (a sliding window).
   A signal-to-noise filter based on the Rose criterion removes windows with an SNR below 5 (:doc:`methods/noise_floor`).
   The thesis names this mode RIS-Classic and describes it as deterministic.
   The rank ``random`` is the exception (see :ref:`P07 <pitfall-p07>`).

``ris-ai-mode``
   Candidates come from the objects that a segmentation model finds.
   The model is Segment Anything for Microscopy (µSAM) with the generalist light-microscopy model ``vit_b_lm`` [Archit2025]_.
   The model is used as distributed, without fine-tuning.
   The segmentation step replaces the sliding-window search and the SNR filter.
   The centroids of the segmented objects become the candidates.
   A grid search completes the list when the objects do not provide enough windows.
   The thesis names this mode RIS-AI.

Both engines share the scoring and the selection stages.

Limitations
-----------

The thesis states these limitations.

* RIS depends on user-defined parameters: the window scale and the criterion and the number of ROIs.
  The user must justify the choice relative to the biological question.
* The criteria are first-order descriptors: energy and contrast and entropy.
  They do not represent every property of an image.
* RIS can select imaging artefacts or noise-dominated regions when these produce high criterion values.
  The signal-to-noise filter reduces this risk.
* When the selected ROIs cover a large fraction of the image the difference between local ROI analysis and whole-image analysis becomes small.
* ``ris-ai-mode`` needs more processing time than ``ris-classic`` on the synthetic images of the thesis.
  The median time per image was 41.7 to 41.9 s for ``ris-ai-mode`` and 0.25 to 1.61 s for ``ris-classic``.
  On the real images of the thesis ``ris-ai-mode`` needed 890 s for one image with the energy criterion and 712 s for one image with the entropy criterion.

Pipeline
--------

.. code-block:: text

                      load image  (any format -> 8-bit grayscale)
                                  |
                       window shape  (height, width, grid step)
                                  |
            +---------------------+----------------------+
            |  ris-classic                             |  ris-ai-mode
            |                                            |
   sliding window grid                          segmentation model
            |                                            |
   noise-floor prefilter (vectorised)           object centroids
            |                                            |
            |                                   centroid -> window
            |                                            |
            |                                   noise-floor test (scalar)
            +---------------------+----------------------+
                                  |
                      score each window with the criterion
                                  |
                  greedy selection of non-overlapping windows
                                  |
                       (ai-mode only) grid fallback
                                  |
          CSV table | location plot | ROI crops | JSON and PDF report

Each box has a method page in :doc:`methods/index`.

How to read a method page
-------------------------

Every method page contains these ten sections in this order.

1. What is this method
2. What is this method used for
3. How to use this method
4. How to interpret the results
5. The logic in simple terms
6. A conceptual example
7. The algorithms
8. If this method fails
9. References
10. Further reading and see also

Each page ends with a short troubleshooting block.
The block links to the entries of the :doc:`pitfalls report <troubleshooting/index>`.

Notation
--------

An image is a two-dimensional array :math:`I` with :math:`H` rows and :math:`W` columns.
A pixel holds an integer between 0 and 255.

A window is the part of the image that starts at row :math:`r` and column :math:`c`.
It has :math:`h` rows and :math:`b` columns.
It contains :math:`N = h \cdot b` pixels.

The symbol :math:`\mu_w` is the mean of the window.
The symbol :math:`\sigma_w` is the population standard deviation of the window.
The population standard deviation divides by :math:`N` and not by :math:`N-1`.

Evidence labels
---------------

The troubleshooting report uses two labels.

``executed``
   The behaviour was reproduced by running the code of this repository in its virtual environment.

``source``
   The behaviour was read from the source code and was not executed.
