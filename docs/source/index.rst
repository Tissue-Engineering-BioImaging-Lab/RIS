SARIS Documentation
===================

SARIS (Scale-Aware Region Identification System) selects regions of interest (ROIs) from microscopy images.
The window size follows the image size through a scale fraction.
Each candidate window receives a score from one criterion.
The software returns a fixed number of windows that do not overlap.

This documentation describes every method implemented in the project.
Each method page answers the same ten questions in the same order.
The troubleshooting section lists the pitfalls that were identified by reading the source and by executing the code.

.. toctree::
   :maxdepth: 2
   :caption: Start here

   overview
   installation
   usage

.. toctree::
   :maxdepth: 2
   :caption: Methods

   methods/index

.. toctree::
   :maxdepth: 2
   :caption: Troubleshooting

   troubleshooting/index

.. toctree::
   :maxdepth: 1
   :caption: Back matter

   references

Indices and tables
------------------

* :ref:`genindex`
* :ref:`search`
