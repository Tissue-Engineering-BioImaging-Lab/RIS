ROI rendering and tabular output
================================

Source: ``lib/auto_roi/plot_rois_location.py`` and ``analyze_auto_roi.py`` and ``lib/misc/save_roi_metadata.py`` and ``generate_pdf.py``

What is this method
-------------------

The output stage writes the results of one image.
It draws the selected ROIs on the image and writes a table and a metadata file and a PDF report.

What is this method used for
----------------------------

The files document which windows were chosen and with which parameters.
The coordinates allow measurements on the original image.

How to use this method
----------------------

The engine calls the stage after the selection.
The user reads the files in the output folder.
The file list appears in :doc:`/usage`.

How to interpret the results
----------------------------

Location plot:
   A copy of the image at native resolution.
   Each ROI appears as a rectangle with its rank label.
   The rectangle is :math:`h \times h` with :math:`h` the number of window rows.
   The labels start at 1.

CSV in the ``csv`` folder:
   One row per ROI.
   ``position_x`` is the column and ``position_y`` is the row of the top-left corner.
   ``criteria_value`` is the score.

JSON metadata:
   The input parameters and one block per ROI.
   ``roi-coordinates`` is ``(row, column)``.
   The AI engine adds the segmentation counters.

ROI crops:
   File names contain the criterion and the rank and the position.
   The first ROI has the rank 2 in the file name (see :ref:`P09 <pitfall-p09>`).

The logic in simple terms
-------------------------

1. Draw a box for each chosen window on a copy of the image.
2. Write one table row per window.
3. Write the settings and the window list into a metadata file.
4. Write a PDF that shows the same information.

A conceptual example
--------------------

You process 20 images.
For each image you get a picture with five numbered boxes and a table with five rows.
You open the table in a spreadsheet and use the row and column numbers to cut the same five regions out of the raw image.

The algorithms
--------------

No numerical algorithm applies.
``PIL.ImageDraw`` draws the rectangles and the labels without resampling.
``pandas.DataFrame.to_csv`` writes the table.
The metadata function writes JSON and builds the PDF from the metadata.

If this method fails
--------------------

* When the engine raises an exception no files are guaranteed.
  Folders can exist without content.
  Run the engine function directly to see the exception.
* Rebuild a plot from the CSV with matplotlib when the plot is missing.

References
----------

No external reference.

Further reading and see also
----------------------------

* :doc:`export_normalisation` for the crops.
* :doc:`parallel_batch` for batch execution.

Troubleshooting
---------------

* :ref:`P09 <pitfall-p09>` The same ROI carries two rank numbers.
* :ref:`P15 <pitfall-p15>` Metadata labels are swapped or hold another quantity.
* :ref:`P25 <pitfall-p25>` Files with the same stem overwrite each other.
* :ref:`P04 <pitfall-p04>` The plot and the JSON use the number of rows for both window sides.
