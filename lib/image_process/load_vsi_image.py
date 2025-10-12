
import os as os
import glob as glob
import aicsimageio as aicsimageio
from .convert_to_8_bit import convert_to_8_bit
# ==============================================================================
def load_vsi_image( image_file_path_ ):
  """
  Load a TIF image using tifffile and ensure it is in 8-bit format.
  If the image is 16-bit, convert it to 8-bit.
  """

  file_extension = os.path.splitext(image_file_path_.lower())[1]
  
  if file_extension in ['.tif', '.tiff']:
    image_data =aicsimageio.AICSImage( image_file_path_ )
    
    
    # todo - function RGB to GRAY two versions 8 bit and 16 bit
    # - if three channels
    # - CE normalize each channel,
    # - divide each channelby 256,
    # - convert to 8bit 
    # - merge the channels
    # - apply CLAHE
    
    image = convert_to_8_bit( image_data )
    
  else:
    raise ValueError(f"{image_file_path_}Not a TIF file.")

  return image
# ==============================================================================
# == Unittest
if __name__ == "__main__":
  # ! Passed the test 8-Jun-2025
  import matplotlib.pyplot as plt

  loaded_image = load_tif_image("../../../test_images/7188_15F_A_4.tif")
  plt.imshow( loaded_image, cmap="gray" )
  plt.axis('off')
  plt.tight_layout()
  plt.show()
# ==============================================================================  