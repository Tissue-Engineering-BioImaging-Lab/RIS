import os as os
import cv2 as cv2
import numpy as np
import skimage as ski
import matplotlib.pyplot as plt
import lib as lib
import tqdm as tqdm

# //                                                                            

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

  # main_folder = "../00_image_datasets/tunde_dataset/clean_auto_roi/full_channels/2d_plate4/"
  # main_folder = "../00_image_datasets/josh_dataset/Lung/7017_20M_NA/"
  main_folder = "../00_image_datasets/synthetic_images/auto_roi/"

  for file in tqdm.tqdm( os.listdir( main_folder ) ):
    
    path_to_file = f"{main_folder}{file}"
    path_to_file = os.path.join( main_folder, file )

    image_format = path_to_file.split(".")[-1]
    
    # Josh
    if image_format == "tif":
      image = lib.load_tif_image( path_to_file )

    # Tunde
    elif image_format == "jpg":
      rgb_image = ski.io.imread( path_to_file )
      image = cv2.cvtColor( rgb_image, cv2.COLOR_RGB2GRAY )
      image = ski.util.img_as_float( image )

    # Synthetic
    elif image_format == "png":
      image = ski.io.imread( path_to_file, as_gray = True  )
      # image = lib.convert_to_8_bit( raw_image )

    else:
      raise ValueError( f"{path_to_file} is not a valid image file." )
    
    image = lib.convert_to_8_bit( image )

    # plt.imshow( image, cmap="gray" )
    # plt.axis('off')
    # plt.title( path_to_file)
    # plt.tight_layout()
    # plt.show()
    # plt.close()

    for criteria in criterias :

      rank = "highest"
      if criteria in [ "glcm-homogenity","glcm-energy" ]: rank = "lowest" 

      args = {
        "Criteria": criteria,
        "Window Scale": 0.1,
        "Jump Step": 1.0,
        "Number Samples": 3,
        "Rank": rank, # Implement Average rank 
        "Plot" : True,
      }

      lib.calculate_auto_roi( image, args, file )

# //                                                                            

if __name__ == "__main__":
  main()