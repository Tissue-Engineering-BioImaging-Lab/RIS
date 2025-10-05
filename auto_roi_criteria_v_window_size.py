
import os as os
import lib as lib
import numpy as np
import tqdm as tqdm
import multiprocessing as mp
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
def mp_process( args_ ):
  folder, criteria, jump_step = args_
  rank = "highest" if criteria in ["signal-energy", "signal-entropy", "classic-contrast"] else "lowest"
  results = []
  
  for file in os.listdir( folder ):
    
    path_to_file = os.path.join( folder, file )
    image = lib.image_process.load_any_image( path_to_file )
    
    for window_scale in np.arange(0.05, 0.5, 0.05):
      args_dict = {
        "Criteria": criteria,
        "Window Scale": window_scale,
        "Jump Step": jump_step,
        "Number Samples": 5,
        "Rank": rank,
      }
      lib.auto_roi.calculate_auto_roi(image, args_dict, file)

  return results
# ==============================================================================
def main():

  tunde_dapi_folder = "../00_image_datasets/tunde_dataset/DAPI/"
  tunde_mtdr_folder = "../00_image_datasets/tunde_dataset/MTDR/"
  tunde_phalloidin_folder = "../00_image_datasets/tunde_dataset/Phalloidin/"
  josh_folder = "../00_image_datasets/josh_dataset/Lung/7017_20M_NA/"
  synthetic_folder = "../00_image_datasets/synthetic_images/auto_roi/"
  synthetic_2_folder = "../00_image_datasets/synthetic_images/large_patches/"
  nadia_20x_folder = "../00_image_datasets/Images_savaged_Nadia/"

  # folder = tunde_dapi_folder
  # folder = tunde_mtdr_folder
  # folder = tunde_phalloidin_folder
  # folder = josh_folder
  # folder = synthetic_folder
  # folder = synthetic_2_folder
  # folder = nadia_20x_folder

  # criteria = "classic-contrast"
  
  dataset_folders = [
    tunde_dapi_folder,
    tunde_mtdr_folder,
    tunde_phalloidin_folder,
    josh_folder,
    synthetic_folder,
    synthetic_2_folder,
    nadia_20x_folder
  ]

  criterias = [
    "signal-energy",
    "signal-entropy",
    "classic-contrast",
    "signal-snr",
  ]

  jump_step = 0.025
  percetage_treads = 0.75

  tasks = [
    (folder, criteria, jump_step) for folder in dataset_folders for criteria in criterias
  ]
  num_treads = os.cpu_count()
  treads_to_use = int( num_treads * percetage_treads ) if num_treads != None else 1

  with mp.Pool( processes= treads_to_use ) as pool:
    list(
      tqdm.tqdm(
        pool.imap_unordered(
          mp_process,
          tasks
        ),
        total = len( tasks )
      )
    )

# ==============================================================================
# == Unit test
if __name__ == "__main__":
  main()