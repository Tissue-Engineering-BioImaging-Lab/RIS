import os as os
import lib as lib
import pandas as pd
# ==============================================================================
RESULTS_FOLDER = "./results/stats"
# ==============================================================================
import git as git
version = len( list( git.Repo(".").iter_commits( 'HEAD' ) ) )
released = 0
patched = 0
# ==============================================================================
lib.logger.LoggerFactory.configure()
log = lib.logger.LoggerFactory.get_logger()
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
  
  log.info("Start analyze_criteria_v_window_size.py")

  nadia_shg = "./var/backup_results/nadia-shg-20x_criteria-v-window-size_24-sept"
  josh_shg = "./var/backup_results/josh-shg-63x_criteria-v-window-size_23-setp"
  tunde_dapi = "./var/backup_results/tunde-dapi_criteria-v-window-size_25-sept"
  tunde_mtdr = "./var/backup_results/tunde-mtdr_criteria-v-window-size_27-sept"
  tunde_phalloidin = "./var/backup_results/tunde-phalloidin_criteria-v-window-size_27-sept"
  synthetic_images = "./var/backup_results/small-synthetic-image_criteria-v-window-size_24-sept"
  large_synthetic_images = "./var/backup_results/large-synthetic-images_criteria-v-window-size_25-sept"
  
  list_data_dir = [
    nadia_shg, 
    josh_shg,
    tunde_dapi,
    tunde_mtdr,
    tunde_phalloidin,
    synthetic_images,
    large_synthetic_images
  ]

  # ! Assert that directories exist
  for path_to_dir in list_data_dir:
    assert os.path.isdir(path_to_dir), f"{path_to_dir} is not a valid directory."
    log.debug( f"{path_to_dir} is a valid directory." )

  path_to_dir = nadia_shg
  dataset_name = path_to_dir.split( "/" )[-1].split("_")[0]
  log.debug( f"Dataset name: {dataset_name}" )

  if os.path.isfile( '{RESULTS_FOLDER}/{dataset_name}_raw_df.csv' ):
    dataset_00 = pd.read_csv( '{RESULTS_FOLDER}/{dataset_name}' )
  else:
    dataset_00 = lib.stats.read_dataset( path_to_dir, dataset_name )

  if os.path.isfile( '{RESULTS_FOLDER}/{dataset_name}_clean_df.csv' ):
    dataset_01 = pd.read_csv( '{RESULTS_FOLDER}/{dataset_name}_clean_df.csv' )
  else:
    dataset_01 = lib.stats.standardize_dataset( dataset_00, dataset_name )

  lib.stats.plot_dataset( dataset_01, dataset_name )
  # export_dataset( dataset_01, dataset_name )

# ==============================================================================
if __name__ == "__main__":
  main()