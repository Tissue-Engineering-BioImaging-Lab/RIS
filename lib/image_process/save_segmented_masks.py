import os
import numpy as np
import matplotlib.pyplot as plt
import tifffile as tif
from .convert_to_8_bit import convert_to_8_bit

# ==============================================================================
def save_segmented_masks(
    mask_,
    mask_name_,
    save_path_
  ):
  ''' 
  It save one file at a time.
  '''
  file_name = os.path.splitext(os.path.basename(save_path_))[0]

  results_path_dir = os.path.join( save_path_ )
  os.makedirs(results_path_dir, exist_ok=True)

  mask_name = str( mask_name_ )

  mask_name = mask_name.replace(" ", "_")[:40]

  tif_mask_path = os.path.join(
    results_path_dir, f"{file_name}_{mask_name}.tif"
  )
  
  jpg_mask_path = os.path.join(
    results_path_dir, f"{file_name}_{mask_name}.ong"
  )
  
  mask = mask_.astype(np.float32)

  converted_image = convert_to_8_bit( mask )

  # Saving .tif did not worked 
  #   Pillow
  #   Scikit image 
  #   matplotlib

  tif.imwrite(tif_mask_path, converted_image, photometric="minisblack")
  plt.imsave(jpg_mask_path, mask, cmap='gray', format='jpg')

  return True
# ==============================================================================
# == Unittest
# ! Passed the test 8-Jun-2025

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