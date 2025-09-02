from calendar import c
import numpy as np
import glob as glob
import tifffile as tif
from .convert_to_8_bit import convert_to_8_bit

# ==============================================================================
def load_tif_image( image_file_path_ ):
  """
  Load a TIF image using tifffile and ensure it is in 8-bit format.
  If the image is 16-bit, convert it to 8-bit.
  """

  image_data = tif.imread( image_file_path_ )
  image = np.array( image_data, dtype=np.float64 )

  if image.dtype != np.uint8:

    image = convert_to_8_bit( image )

  return image

# ==============================================================================
# == Unittest

# ! Passed the test 8-Jun-2025
# - Comment the PyQt5 block when testing !

if __name__ == "__main__":
  
  import matplotlib.pyplot as plt

  loaded_image = load_tif_image("../../../test_images/7188_15F_A_4.tif")
  plt.imshow( loaded_image, cmap="gray" )
  plt.axis('off')
  plt.tight_layout()
  plt.show()

# == EOF
# ==============================================================================  