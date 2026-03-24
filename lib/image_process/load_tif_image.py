
import os as os
import PIL as pil
import lib as lib
import glob as glob
from .convert_to_8_bit import convert_to_8_bit

# ==============================================================================

def load_tif_image( image_file_path_ ):
  log = lib.log.Logger.get_logger()
  """
  Load a TIF image using tifffile and ensure it is in 8-bit format.
  If the image is 16-bit, convert it to 8-bit.
  """

  file_extension = os.path.basename(image_file_path_).split(".")[-1]
  
  if file_extension in ['.tif', '.tiff']:
    log.debug( f"Loading image: {image_file_path_}" )
    lib.log.Logger.flush_all()
    image_data = pil.Image.open( image_file_path_ )
    image = convert_to_8_bit( image_data )
    
  else:
    log.error( f"Error: {image_file_path_}Not a TIF file." )
    lib.log.Logger.flush_all()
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