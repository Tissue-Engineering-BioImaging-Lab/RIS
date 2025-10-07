import os
import numpy as np
import matplotlib.pyplot as plt
import PIL as pil
from .convert_to_8_bit import convert_to_8_bit
# ==============================================================================
OUTPUT_FORMAT = "svg"
TIF_OUTPUT_FORMAT = "tif"
# ==============================================================================
def save_segmented_masks(
    image_,
    ouptut_filename_,
  ):
  ''' 
  Function that saves image as TIF files.
  '''
  output_filename_ = ouptut_filename_.split( "." )[0]

  
  for index, (key, value) in enumerate( image_.items() ):
    
    image = value[1].astype(np.float32)
    converted_image = convert_to_8_bit( image )

    # Saving .tif did not worked 
    #   Pillow
    #   Scikit image 
    #   matplotlib
    safe_key = str(key).replace('np.int64', '').replace('(', '').replace(')', '').replace(',', '_').replace(' ', '')

    tif_image_path = f"{output_filename_}_{safe_key}-{index}.{TIF_OUTPUT_FORMAT}"
    jpg_image_path = f"{output_filename_}_{safe_key}-{index}.{OUTPUT_FORMAT}"

    pil_image = pil.Image.fromarray( converted_image )
    pil_image.save(tif_image_path, format="TIFF")
    plt.imsave( jpg_image_path, image, cmap='gray', format=f'{OUTPUT_FORMAT}')

# ==============================================================================
# == Unittest
if __name__ == "__main__":

  import icecream as ic
  from load_tif_image import load_tif_image

  image = load_tif_image( "../../../test_images/7188_15F_A_4.tif" )
  plt.imshow(image)
  plt.axis('off')
  plt.tight_layout()  
  plt.show()

  # ! Use "results"
# ==============================================================================