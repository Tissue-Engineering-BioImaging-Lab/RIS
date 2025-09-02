import os as os
import numpy as np
import skimage as ski
import matplotlib.pyplot as plt
import lib as lib

# //                                                                            

def main():

  shg_tif_path = "../00_image_datasets/josh_dataset/Lung/7017_20M_NA/"
  mitochondria_czi_path = "../00_image_datasets/malak_dataset/old/of1/A1.Ctrl"

  main_folder = shg_tif_path

  for file in os.listdir( main_folder ):
    path_to_file = f"{main_folder}{file}"
    image = lib.load_tif_image( path_to_file )

    plt.imshow( image, cmap="gray" )
    plt.tight_layout()
    plt.axis("off")
    plt.show()
    plt.close()

# //                                                                            

if __name__ == "__main__":
  main()