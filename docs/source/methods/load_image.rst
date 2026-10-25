Image loading and 8-bit conversion
==================================

Source: ``lib/image_process/load_any_image.py``

What is this method
-------------------

``load_any_image`` reads an image file and returns a NumPy array of type ``uint8``.
Every later function of SARIS requires this type.

What is this method used for
----------------------------

Microscopes write many file formats and bit depths.
The method gives the engine one input type.
It runs once per image before any window is generated.

How to use this method
----------------------

The user provides a path to a file with one of these extensions: ``tif`` and ``tiff`` and ``png`` and ``jpg`` and ``jpeg``.
The letter case of the extension does not matter.

.. code-block:: python

   import lib
   image = lib.image_process.load_any_image("input/sample.tif")
   print(image.dtype, image.shape)

The user must supply single-channel data.
A colour TIFF stays three-dimensional and fails later (see :ref:`P06 <pitfall-p06>`).

How to interpret the results
----------------------------

The result is a two-dimensional array of integers between 0 and 255.
Grey level 0 is the lowest value of the source range and 255 the highest.
The mapping depends on the source type:

* ``uint8`` data stays unchanged.
* ``uint16`` data shifts right by 8 bits (division by 256).
* Floating-point data in the range 0 to 1 becomes ``round(255 x)``.

The conversion is not a contrast stretch.
A 16-bit image with a narrow intensity range uses a few grey levels after the conversion (see :ref:`P05 <pitfall-p05>`).

The logic in simple terms
-------------------------

1. Look at the end of the file name.
2. Open the file with the reader that fits the extension.
3. Turn the pixels into an array.
4. Convert the byte order to the order of the computer.
5. Shrink the numbers to the range 0 to 255.

A conceptual example
--------------------

A camera stores a picture with numbers between 0 and 65535.
The method divides each number by 256 and drops the remainder.
A pixel of 65535 becomes 255.
A pixel of 1000 becomes 3.
Two pixels of 1000 and 1100 both become 3 and 4 and the small difference shrinks.

The algorithms
--------------

TIFF files open with ``PIL.Image.open``.
PNG and JPEG files open with ``skimage.io.imread(as_gray=True)``.
The grey conversion of scikit-image uses the luminance weights :math:`Y = 0.2125 R + 0.7154 G + 0.0721 B`.
The array receives native byte order when the file stores another order.
``skimage.util.img_as_ubyte`` performs the final conversion.

If this method fails
--------------------

The method raises an exception for an unknown extension and for an unreadable file.
Alternatives:

* Convert the file to 8-bit PNG or TIFF with FIJI/ImageJ (Image > Type > 8-bit) and use that file.
* Split channels and frames into separate files before loading.
* Read the file with ``tifffile.imread`` and pass a ``uint8`` array to ``calculate_auto_roi`` directly.

References
----------

[vanderWalt2014]_ for scikit-image.
[Harris2020]_ for NumPy.

Further reading and see also
----------------------------

* :doc:`window_shape` is the next step.
* ``skimage.util.img_as_ubyte`` in the scikit-image documentation.
* The Pillow documentation on TIFF support.

Troubleshooting
---------------

* :ref:`P05 <pitfall-p05>` 12-bit data collapses to 16 grey levels.
* :ref:`P06 <pitfall-p06>` Multichannel and multipage TIFF files.
* :ref:`P17 <pitfall-p17>` Only 8-bit integer arrays reach the engine.
* :ref:`P28 <pitfall-p28>` Unsupported extension or missing file.
* :ref:`P16 <pitfall-p16>` The wrappers return ``None`` when loading fails.
