
import os as os
import glob as glob
import nd2 as nd2
from .convert_to_8_bit import convert_to_8_bit
# ==============================================================================
def load_tif_image( image_file_path_ ):
  """
  Load a nd2 image using nd2 module and ensure it is in 8-bit format.
  If the image is 16-bit, convert it to 8-bit.
  """

  file_extension = os.path.splitext(image_file_path_.lower())[1]

  if file_extension in ['.nd2']:

    image_data = nd2.ND2File( image_file_path_ )

    # todo: if three channels merge them, then convert to single channel

    assert image_data.metadata.channels == 1, f'Error: Current implementation only supports single channel images. {image_file_path_} has {image_data.metadata.channels} channels.'

    image = convert_to_8_bit( image_data )

  else:
    raise ValueError(f"{image_file_path_}Not a nd2 file.")

  return image
# ==============================================================================
# == Unittest
if __name__ == "__main__":
  # ! Passed the test 8-Jun-2025
  import matplotlib.pyplot as plt

  loaded_image = load_tif_image("../../../00_image_datasets/zoo_format/Cam_WF-3color - Denoised - Clarified.nd2")
  plt.imshow( loaded_image, cmap="gray" )
  plt.axis('off')
  plt.tight_layout()
  plt.show()
# ==============================================================================