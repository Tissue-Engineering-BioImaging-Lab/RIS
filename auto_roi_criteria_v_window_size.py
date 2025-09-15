import os as os
import lib as lib
import cv2 as cv2
import numpy as np
import tqdm as tqdm
import skimage as ski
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

  main_folder = "../00_image_dataset s/tunde_dataset/clean_auto_roi/full_channels/2d_plate4/"
  # main_folder = "../00_image_datasets/josh_dataset/Lung/7017_20M_NA/"
  # main_folder = "../00_image_datasets/synthetic_images/auto_roi/"
  # main_folder = "../00_image_datasets/Nadia_SHG/preprocessed/"

  for file in tqdm.tqdm( os.listdir( main_folder ) ):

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
      # image = lib.convert_to_8_bit( raw_image )

    else:
      raise ValueError( f"{path_to_file} is not a valid image file." )

    criteria = "glcm-homogenity"

    for window_scale in [ 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9 ]:

      for jump_step in [ 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9 ]:

          rank = "highest" if criteria not in [ "glcm-homogenity","glcm-energy" ] else "lowest"
          args = {
            "Criteria": criteria,
            "Window Scale": window_scale,
            "Jump Step": jump_step,
            "Number Samples": 3,
            "Rank": rank, # Implement Average rank
            "Plot" : True,
          }

          lib.calculate_auto_roi( image, args, file )

# ==============================================================================
# == Unit test

if __name__ == "__main__":
  main()