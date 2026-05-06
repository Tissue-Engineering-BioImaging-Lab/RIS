import os as os
import lib as lib
import tqdm as tqdm
import multiprocessing as mp
from argparse import ArgumentParser
import logging as logging
from lib.log import Logger
import datetime as dt
# ==============================================================================
RESULTS_FOLDER = "./results/stats"
# ==============================================================================
parser = ArgumentParser( description="Log Level" )
parser.add_argument(
  '--log',
  type = str,
  choices = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'],
  default = 'WARNING',
  help = "Set log level output to console"
)
args = parser.parse_args()
log_level_ = getattr( logging, args.log.upper(), logging.WARNING )
# ==============================================================================
logfile_name = os.path.basename(__file__).split('.')[0]
Logger.configure( name_ = logfile_name, level_ = log_level_)
# ==============================================================================
version = 1
released = 0
patched = 0
# ==============================================================================
__author__    = f"Guilherme Contesini dos Santos"
__copyright__ = f"Copyright (c) 2025 {__author__}"
__license__   = f"GLPv3"
__version__   = f"{released}.{patched}.{version}"
__email__     = f"gcontesini@gmail.com"
__status__    = f"under development"
__date__      = f"{dt.datetime.now().strftime('%Y-%m-%d_%H-%M-%S_')}"

# ==============================================================================
def single_run( dataset_folders, args_dicts, output_folder ):

  for dataset in tqdm.tqdm( dataset_folders, desc="Datasets", position=0):
    files = [
      file for file in os.listdir(dataset)
      if file.lower().endswith(('.tif', '.tiff', '.png', '.jpg', '.jpeg'))
    ]

    for file in tqdm.tqdm(files, desc="Files", position=1, leave=False):
      path_to_file = os.path.join(dataset, file)
      image = lib.image_process.load_any_image(path_to_file)
      output_filename = os.path.join(output_folder, os.path.splitext(file)[0])

      for args_dict in tqdm.tqdm(args_dicts, desc="Criterias", position=2, leave=False):
        lib.auto_roi.calculate_auto_roi(image, args_dict, output_filename)

# ==============================================================================
def thread_process( args_ ):
  log = Logger.get_logger()

  folder, file, args_dict, output_folder = args_

  path_to_file = os.path.join( folder, file )
  image = lib.image_process.load_any_image( path_to_file )

  log.info( f"Processing {file}." )
  output_filename = os.path.join(output_folder, os.path.splitext(file)[0])

  lib.auto_roi.calculate_auto_roi(image, args_dict, output_filename)

  return None

# ==============================================================================
def parallel_run( dataset_folders, args_dicts, output_folder ):

  log = Logger.get_logger()

  tasks = []
  for folder in dataset_folders:
    files = [
      file for file in os.listdir( folder )
      if file.lower().endswith(('.tif', '.tiff', '.png', '.jpg', '.jpeg'))
    ]
    for file in files:
      for args_dict in args_dicts:
        tasks.append( (folder, file, args_dict, output_folder) )

  percentage_threads = 0.5
  num_threads = os.cpu_count()

  threads_to_use = int( num_threads * percentage_threads ) if num_threads else 1

  with mp.Pool( processes=threads_to_use ) as pool:
    list(
      tqdm.tqdm(
        pool.imap_unordered(
          thread_process,
          tasks
        ),
        total=len( tasks ),
        leave=False
      )
    )

# ==============================================================================
def main():
  log = Logger.get_logger()

  image_folder = "/home/contesini/z9_LOCAL_TRASH/quick_energy_auto-ROI"
  output_folder = "results/"

  dataset_folders = [
    image_folder
  ]

  criterias = [
    "classic-contrast",
    # "signal-entropy",
    # "signal-energy",
  ]
  rank = "highest"
  # rank = "lowest"
  # rank = "random"
  imaging_mode = 'fluorescent'
  jump_step = 0.02
  # jump_step = 1
  number_samples = 10
  window_scales = [ 0.04 ]
  # window_scales = [0.04, 0.08, 0.16]

  # ===========================================================================
  args_dicts = []
  for window_scale in window_scales:
    for criteria in criterias:
      args_dict = {
        "criteria": criteria,
        "window_scale": window_scale,
        "jump_step": jump_step,
        "number_samples": number_samples,
        "rank": rank,
        "mode": imaging_mode
      }
      args_dicts.append( args_dict )

  # =========================================================================== Single-process
  # log.debug("Calling single run!")
  # single_run( dataset_folders, args_dicts, output_folder )

  # =========================================================================== Multi-process
  log.debug("Calling parallel run!")
  parallel_run( dataset_folders, args_dicts, output_folder )

# ==============================================================================
# == Unit test
if __name__ == "__main__":
  main()