import os as os
import lib as lib
import cv2 as cv2
import numpy as np
import tqdm as tqdm
import skimage as ski
import icecream as ic
import matplotlib.pyplot as plt

# ==============================================================================

def main():

  criterias = [
    "glcm-homogenity",
    "glcm-energy",
    "glcm-entropy",
    "glcm-contrast",
    "signal-energy",
    "signal-entropy",
    "signal-snr",
    "classic-contrast",
  ]

  tunde_dapi_folder = "../00_image_datasets/tunde_dataset/DAPI/"
  tunde_mtdr_folder = "../00_image_datasets/tunde_dataset/MTDR/"
  tunde_phalloidin_folder = "../00_image_datasets/tunde_dataset/Phalloidin/"
  josh_folder = "../00_image_datasets/josh_dataset/Lung/7017_20M_NA/"
  synthetic_folder = "../00_image_datasets/synthetic_images/auto_roi/"
  synthetic_2_folder = "../00_image_datasets/synthetic_images/large_patches/"
  nadia_20x_folder = "../00_image_datasets/Images_savaged_Nadia/"

  # main_folder = tunde_dapi_folder
  # main_folder = tunde_mtdr_folder
  main_folder = tunde_phalloidin_folder
  # main_folder = josh_folder
  # main_folder = synthetic_folder
  # main_folder = synthetic_2_folder
  # main_folder = nadia_20x_folder

  criterias = [ 
    "signal-energy",
    "signal-entropy",
    "signal-snr",
    "classic-contrast",
   ]

  criteria = "classic-contrast"
  rank = "highest"
  jump_step = 0.025

  for criteria in  criterias:

    for file in  tqdm.tqdm( os.listdir( main_folder ) ):

      path_to_file = f"{main_folder}{file}"
      path_to_file = os.path.join( main_folder, file )

      image_format = path_to_file.split(".")[-1]

      # Josh and Nadia
      if image_format == "tif":
        image = lib.load_tif_image( path_to_file )

      # Tunde
      elif image_format == "jpg":
        rgb_image = ski.io.imread( path_to_file )
        image = cv2.cvtColor( rgb_image, cv2.COLOR_RGB2GRAY )

      # Synthetic
      elif image_format == "png":
        image = ski.io.imread( path_to_file, as_gray = True  )
        # image = lib.convert_to_8_bit( image )

      else:
        raise ValueError( f"{path_to_file} is not a valid image file." )

      for window_scale in np.arange( 0.1, 1.0, 0.1 ):

        args = {
          "Criteria": criteria,
          "Window Scale": window_scale,
          "Jump Step": jump_step,
          "Number Samples": 5,
          "Rank": rank, # Implement Average rank
          "Plot" : True,
        }

        lib.calculate_auto_roi( image, args, file )

# ==============================================================================
# == Unit test

if __name__ == "__main__":
  main()