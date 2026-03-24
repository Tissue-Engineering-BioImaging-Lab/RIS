
import os
import lib as lib
import PIL as pil
import numpy as np
import matplotlib 
import matplotlib.pyplot as plt

matplotlib.use('Agg')

# ==============================================================================

OUTPUT_FORMAT = "png"
TIF_OUTPUT_FORMAT = "tif"

# ==============================================================================

def save_segmented_masks(
    image_,
    ouptut_filename_,
  ):
  '''
  Function that saves image as TIF and PNG files.
  '''
  
  output_filename_ = ouptut_filename_.split( "." )[0]
  
  for index, (key, value) in enumerate( image_.items() ):

    image = value[1].astype( np.float32 )
    converted_image = lib.image_process.convert_to_8_bit( image )

    # ! Saving .tif with following modules did not worked !
    #   ~ scikit-image
    #   ~ matplotlib
    #   ~ aicsimageio
    #   ~ opencv2

    safe_key = str(f"{int(key[0])}_{int(key[1])}")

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