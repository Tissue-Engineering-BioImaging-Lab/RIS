Overview
========

What SARIS does
---------------

An experiment often produces many images.
A measurement needs one or a few regions from each image.
Choosing those regions by hand introduces variation between operators.
SARIS replaces the manual choice with a repeatable rule.

The rule has four parts:

1. Define the window size as a fraction of the image size.
2. Generate candidate windows.
3. Score each candidate with one criterion.
4. Keep the best candidates that do not overlap.

Two engines generate the candidates.

``saris-classic``
   Candidates come from a regular grid of window positions that covers the whole image.

``saris-ai-mode``
   Candidates come from the objects that a segmentation model finds.
   A grid search completes the list when the objects do not provide enough windows.

Both engines share the scoring and the selection stages.

Pipeline
--------

.. code-block:: text

                      load image  (any format -> 8-bit grayscale)
                                  |
                       window shape  (height, width, grid step)
                                  |
            +---------------------+----------------------+
            |  saris-classic                             |  saris-ai-mode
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
