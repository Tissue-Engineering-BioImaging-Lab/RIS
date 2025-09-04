import os as os
import cv2 as cv2
import numpy as np
import skimage as ski
import matplotlib.pyplot as plt
import lib as lib

# //                                                                            

def main():

  shg_tif_path = "../00_image_datasets/josh_dataset/Lung/7017_20M_NA/"
  fluor_jpg_path = "../00_image_datasets/tunde_dataset/clean_auto_roi/full_channels/2d_plate4/"

  main_folder = fluor_jpg_path

  for file in os.listdir( main_folder ):

    path_to_file = f"{main_folder}{file}"
    path_to_file = os.path.join( main_folder, file )
    rgb_image = ski.io.imread( path_to_file )
    image = cv2.cvtColor( rgb_image, cv2.COLOR_RGB2GRAY )

    # plt.imshow( image, cmap="gray" )
    # plt.tight_layout( pad=0.01 )
    # plt.axis( "off" )
    # plt.show()
    # plt.close()

    # image = lib.load_tif_image( path_to_file )
    args = {
      "Criteria": "glcm-homogenity",
      "Plot" : True,
    }

    lib.calculate_auto_roi( image, args, file )


# //                                                                            

if __name__ == "__main__":
  main()