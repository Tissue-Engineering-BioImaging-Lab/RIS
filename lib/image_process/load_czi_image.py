
import os as os
import numpy as np
import aicsimageio as aicsimageio

# ==============================================================================
def load_czi_image( image_file_path_ ):
  
  """
  Load a CZI image using AICSImage module.
  """
 
  if not os.path.isfile( image_file_path_ ):
    raise ValueError(f"{image_file_path_} is not a valid path.")

  if not image_file_path_.endswith( ".czi" ):
    raise ValueError(f"{image_file_path_} is not a valid czi file.")

  aics_image = aicsimageio.AICSImage( image_file_path_ )

  image_channel_1 = aics_image.get_image_data('YX', C = 0, Z = 0, T = 0 )
  # image_channel_2 = aics_image.get_image_data( 'YX', C = 1, Z = 0, T = 0 )
  # image_channel_3 = aics_image.get_image_data( 'YX', C = 2, Z = 0, T = 0  )

  return image_channel_1
  return image_channel_1, image_channel_2, image_channel_3
