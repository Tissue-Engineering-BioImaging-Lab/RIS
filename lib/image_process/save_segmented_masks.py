
import os as os
import lib as lib
# import PIL.Image as pil
import tifffile as tiff
import numpy as np
import matplotlib as mplt
import matplotlib.pyplot as plt
from lib.log import Logger
mplt.use('Agg')

# ==============================================================================

OUTPUT_FORMAT = "png"
TIF_OUTPUT_FORMAT = "tif"

# ==============================================================================

def save_segmented_masks(
    hash_rois_,
    criteria_,
    ouptut_filename_,
    file_tag_ = "",
  ):
  '''
  Function that saves image as TIF and PNG files.
  '''
  log = Logger.get_logger( )
  log.debug("Entering Save Segmented_Masks")
  
  results_dir_path = os.path.dirname( ouptut_filename_ )
  output_filename_ = os.path.splitext( os.path.basename( ouptut_filename_ ) )[0]
  # print(results_dir_path)
  # Value is a list containing the [criteria_value, RoI slice]
  
  for index, (key, value) in enumerate( hash_rois_.items() ):

    image = value[1].astype( np.float32 )
    converted_image = lib.image_process.normalize_to_uint8(
      image,
      low_pct=0,
      high_pct=99
    ) # preserve very dim signal

    
    # ! Saving .tif with following modules did not worked !
    #   ~ scikit-image
    #   ~ matplotlib
    #   ~ aicsimageio
    #   ~ opencv2

    position_key = str(f"{int(key[0])}_{int(key[1])}")

    file_suffix = f"_{file_tag_}" if file_tag_ else ""
    image_name = f"{output_filename_}_criteria-{criteria_}_rank-{index+2}_position-{position_key}{file_suffix}"
    image_path = os.path.join( results_dir_path, image_name )
    
    tiff.imwrite(
      f"{image_path}.{TIF_OUTPUT_FORMAT}",
      converted_image
    )
    # pil_image = pil.fromarray( image )
    # converted_image.save(f"{image_path}.{TIF_OUTPUT_FORMAT}", format="TIFF")
    
    plt.imsave(
      f"{image_path}.{OUTPUT_FORMAT}",
      converted_image,
      format=f'{OUTPUT_FORMAT}',
      cmap="gray"
    )
    log.debug(f"Image Path: {image_path}")
    log.debug(f"Saved RoI: {index+2}, ({key}, {value})")

# ==============================================================================
# == Unittest
if __name__ == "__main__":
  pass