
import os as os
import lib as lib
import tqdm as tqdm
import skimage as ski
# ==============================================================================
RESULTS_FOLDER = "./results/stats"
# ==============================================================================
import argparse as arg
import logging as logging
parser = arg.ArgumentParser( description="Log Level" )
parser.add_argument(
  '--log',
  type = str,
  choices = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'],
  default = 'WARNING',
  help = "Set log level output to console"
)
args = parser.parse_args()
level_ = getattr( logging, args.log.upper(), logging.WARNING )
# ==============================================================================
lib.logger.LoggerFactory.configure( level_ = level_ )
log = lib.logger.LoggerFactory.get_logger( __name__ )
# ==============================================================================
import git as git
version = len( list( git.Repo(".").iter_commits( 'HEAD' ) ) )
released = 0
patched = 0
# ==============================================================================
import datetime as dt
__author__    = f"Guilherme Contesini dos Santos"
__copyright__ = f"Copyright (c) 2025 {__author__}"
__license__   = f"GLPv3"
__version__   = f"{released}.{patched}.{version}"
__email__     = f"gcontesini@gmail.com"
__status__    = f"under development"
__date__      = f"{dt.datetime.now().strftime('%Y-%m-%d_%H-%M-%S_')}"
# ==============================================================================
def main():
  
  criterias = [
    "signal-energy",
    # "signal-entropy",
    # "signal-snr",
    # "classic-contrast",
    # "glcm-homogenity",
    # "glcm-energy",
    # "glcm-entropy",
    # "glcm-contrast",
  ]

  # main_folder = "../00_image_datasets/tunde_dataset/clean_auto_roi/full_channels/2d_plate4/"
  # main_folder = "../00_image_datasets/josh_dataset/Lung/7017_20M_NA/"
  main_folder = "../00_image_datasets/synthetic_images/auto_roi/"

  for filename in tqdm.tqdm( os.listdir( main_folder ) ):
    
    path_to_file = f"{main_folder}{filename}"
    path_to_file = os.path.join( main_folder, filename )

    image_format = path_to_file.split(".")[-1]
    
    # Josh
    if image_format == "tif":
      image = lib.image_process.load_tif_image( path_to_file )

    # Tunde
    elif image_format == "jpg":
      image = ski.io.imread( path_to_file )
      image = ski.util.img_as_float( image )

    # Synthetic
    elif image_format == "png":
      image = ski.io.imread( path_to_file, as_gray = True  )
      # image = lib.convert_to_8_bit( raw_image )

    else:
      raise ValueError( f"{path_to_file} is not a valid image file." )
    
    image = lib.image_process.convert_to_8_bit( image )

    for criteria in criterias :

      rank = "highest"

      args = {
        "Criteria": criteria,
        "Window Scale": 0.1,
        "Jump Step": 1.0,
        "Number Samples": 3,
        "Rank": rank, # Implement Average rank 
        "Plot" : True,
      }

      lib.image_process.calculate_auto_roi( image, args, filename )
# ==============================================================================
if __name__ == "__main__":
  
  
  main()