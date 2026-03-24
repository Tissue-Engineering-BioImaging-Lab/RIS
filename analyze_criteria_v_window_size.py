
import os as os
import lib as lib
import pandas as pd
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
# lib.log.Logger.configure.configure( level_ = level_ )
log = lib.log.Logger.get_logger( __name__ )
# ==============================================================================
# import git as git
# version = len( list( git.Repo(".").iter_commits( 'HEAD' ) ) )
version = 10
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

  log.info("Start analyze_criteria_v_window_size.py")
  output_dir = "results/plots/"
  
  # nadia_shg = "./var/backup_results/nadia-shg-20x_criteria-v-window-size_24-sept"
  # josh_shg = "./var/backup_results/josh-shg-63x_criteria-v-window-size_23-setp"
  # tunde_dapi = "./var/backup_results/tunde-dapi_criteria-v-window-size_25-sept"
  # tunde_mtdr = "./var/backup_results/tunde-mtdr_criteria-v-window-size_27-sept"
  # tunde_phalloidin = "./var/backup_results/tunde-phalloidin_criteria-v-window-size_27-sept"
  # synthetic_images = "./var/backup_results/small-synthetic-image_criteria-v-window-size_24-sept"
  # large_synthetic_images = "./var/backup_results/large-synthetic-images_criteria-v-window-size_25-sept"
  
  nadia_shg = "./var/backup_results/nadia-shg_13-oct-2025/csv"
  malak_dapi = "./var/backup_results/malak-dapi_13-oct-2025/csv"
  malak_mtdr = "./var/backup_results/malak-mtdr_13-oct-2025/csv"
  synthetic_large = './var/backup/results/synthetic-images_2025-oct-26/csv/large'
  synthetic_small = './var/backup/results/synthetic-images_2025-oct-26/csv/small'
  synthetic_fibre = './var/backup/results/synthetic-images_2025-oct-26/csv/fibre'
  synthetic_shell = './var/backup/results/synthetic-images_2025-oct-26/csv/fibre'
  amulya_shg = './var/backup/results/amulya_shg_2025-nov-8/csv'
  
  
  list_data_dir = [
    # nadia_shg,
    # malak_dapi,
    # malak_mtdr,
    # tunde_phalloidin,
    # synthetic_large,
    # synthetic_small,
    # synthetic_fibre,
    # synthetic_shell
    # amulya_shg
  ]

  for path_to_dir in tqdm.tqdm( list_data_dir ):
    
    assert os.path.isdir( path_to_dir ), f"{path_to_dir} is not a valid directory."
    log.debug( f"{path_to_dir} is a valid directory." )

    dataset_name = os.path.basename(path_to_dir)
    
    log.debug( f"Dataset name: {dataset_name}" )

    if os.path.isfile(
      os.path.join(
        RESULTS_FOLDER,
        dataset_name,
        '_raw_df.csv'
      )
    ):
      dataset_00 = pd.read_csv( '{RESULTS_FOLDER}/{dataset_name}' )
    else:
      dataset_00 = lib.stats.read_dataset( path_to_dir, dataset_name )

    if os.path.isfile( 
      os.path.join(
        RESULTS_FOLDER,
        dataset_name,
        '_clean_df.csv'
      )
    ):
      dataset_01 = pd.read_csv(
        os.path.join(
          RESULTS_FOLDER,
          dataset_name,
          '_clean_df.csv'
        )
      )
      
    else:
      dataset_01 = lib.stats.standardize_dataset( dataset_00, dataset_name )

    lib.stats.plot_dataset( dataset_01, dataset_name, output_dir )

    log.info(f"Analysis of {dataset_name} Done")

  log.info("End analyze_criteria_v_window_size.py")
# ==============================================================================
if __name__ == "__main__":

  main()