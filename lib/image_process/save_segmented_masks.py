import os
import numpy as np
import matplotlib.pyplot as plt
import PIL as pil
from .convert_to_8_bit import convert_to_8_bit
# ==============================================================================
RESULTS_FOLDER = "./results/stats"
OUTPUT_FORMAT = "svg"
TIF_OUTPUT_FORMAT = "tif"
# ==============================================================================
def save_segmented_masks(
    image_,
    image_name_,
    save_path_
  ):
  ''' 
  Function that saves image as TIF files.
  '''

  file_name = os.path.splitext(os.path.basename(save_path_))[0]

  os.makedirs( RESULTS_FOLDER, exist_ok=True )

  image_name = str( image_name_ )

  image_name = image_name.replace(" ", "_")[:40]

  tif_image_path = os.path.join(
    RESULTS_FOLDER, f"{file_name}_{image_name}.{TIF_OUTPUT_FORMAT}"
  )
  
  jpg_image_path = os.path.join(
    RESULTS_FOLDER, f"{file_name}_{image_name}.{OUTPUT_FORMAT}"
  )
  
  image = image_.astype(np.float32)

  converted_image = convert_to_8_bit( image )

  # Saving .tif did not worked 
  #   Pillow
  #   Scikit image 
  #   matplotlib
  image.save("output_image.tiff", format="TIFF")
  image.imwrite(tif_image_path, converted_image, photometric="minisblack")
  plt.imsave(jpg_image_path, image, cmap='gray', format=f'{OUTPUT_FORMAT}')

  return True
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
  signal = save_segmented_masks(image, "test", "../../../results")
  ic.ic( signal )
# ==============================================================================