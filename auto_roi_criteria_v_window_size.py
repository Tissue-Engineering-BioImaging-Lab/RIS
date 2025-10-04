
import os as os
import lib as lib
import numpy as np
import tqdm as tqdm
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

  # multithread goes here

  for criteria in  criterias:

    for file in  tqdm.tqdm( os.listdir( main_folder ) ):

      path_to_file = f"{main_folder}{file}"
      path_to_file = os.path.join( main_folder, file )

      image = lib.image_process.load_any_image( path_to_file )

      for window_scale in np.arange( 0.05, 0.5, 0.05 ):

        args = {
          "Criteria": criteria,
          "Window Scale": window_scale,
          "Jump Step": jump_step,
          "Number Samples": 5,
          "Rank": rank,
        }

        lib.auto_roi.calculate_auto_roi( image, args, file )

# ==============================================================================
# == Unit test

if __name__ == "__main__":
  main()