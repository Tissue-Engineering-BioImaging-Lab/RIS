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
# Defaults main() falls back to for any key missing from its arguments_
# dict - also what running `python cli.py` with no flags reproduces, so
# this module's prior standalone dev-script behavior is unchanged.
DEFAULT_ARGUMENTS = {
  "dataset_folders": [ "/home/contesini/z0_LOCAL_TRASH/quick_energy_auto-ROI" ],
  "output_folder": "results/",
  "criterias": [ "classic-contrast" ],
  "window_scales": [ 0.04 ],
  "rank": "highest",
  "imaging_mode": "fluorescent",
  "saris_mode": "classic",
  "jump_step": 0.02,
  "number_samples": 10,
  "parallel": True,
  "log_level": "WARNING",
}
# ==============================================================================
version = 1
released = 0
patched = 0
# ==============================================================================
__author__    = "Guilherme Contesini dos Santos"
__copyright__ = f"Copyright (c) 2025 {__author__}"
__license__   = "GLPv3"
__version__   = f"{released}.{patched}.{version}"
__email__     = "gcontesini@gmail.com"
__status__    = "under development"
__date__      = f"{dt.datetime.now().strftime('%Y-%m-%d_%H-%M-%S_')}"

# ==============================================================================
def calculate_roi_for_mode( image, args_dict, output_filename ):
  if args_dict.get( "saris_mode", "classic" ) == "ai-mode":
    from lib.ai_mode import calculate_sam_auto_roi
    return calculate_sam_auto_roi( image, args_dict, output_filename )
  return lib.auto_roi.calculate_auto_roi( image, args_dict, output_filename )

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
        calculate_roi_for_mode(image, args_dict, output_filename)

# ==============================================================================
def thread_process( args_ ):
  log = Logger.get_logger()

  folder, file, args_dict, output_folder = args_

  path_to_file = os.path.join( folder, file )
  image = lib.image_process.load_any_image( path_to_file )

  log.info( f"Processing {file}." )
  output_filename = os.path.join(output_folder, os.path.splitext(file)[0])

  calculate_roi_for_mode(image, args_dict, output_filename)

  return None

# ==============================================================================
def parallel_run( dataset_folders, args_dicts, output_folder ):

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
def main( arguments_ = None ):
  '''
  Programmatic entry point for SARIS's headless batch dev CLI.

  Lets SARIS be embedded as a module inside another project: import this
  file and call main({...}) directly with a configuration dict, instead
  of invoking it as a standalone script. Any key omitted from
  arguments_ falls back to DEFAULT_ARGUMENTS, so main() (no arguments)
  reproduces this module's prior standalone dev-script behavior exactly.

  Args:
    arguments_ (dict, optional): configuration overrides. Recognized keys:
      dataset_folders (list[str]): input image folders to scan
      output_folder (str): where results are written
      criterias (list[str]): criteria names to sweep
        ("classic-contrast", "signal-energy", "signal-entropy", "signal-snr")
      window_scales (list[float]): window scales to sweep
      rank (str): "highest", "lowest", or "random"
      imaging_mode (str): e.g. "fluorescent", "brightfield", "darkfield"
      saris_mode (str): "classic" (sliding-window) or "ai-mode"
        (segmentation-guided)
      jump_step (float): sliding-window grid step, as a fraction of
        window size
      number_samples (int): ROIs requested per image/criteria/window_scale
        combination
      parallel (bool): True runs parallel_run (multiprocessing.Pool),
        False runs single_run
      log_level (str): "DEBUG", "INFO", "WARNING", "ERROR", or "CRITICAL"
        (only takes effect the first time any caller configures the
        process-wide Logger - a no-op if the host application already did)

  Returns:
    None
  '''
  config = DEFAULT_ARGUMENTS | ( arguments_ or { } )

  log_level_ = getattr( logging, str( config[ "log_level" ] ).upper(), logging.WARNING )
  Logger.configure( name_ = "cli", level_ = log_level_ )
  log = Logger.get_logger()

  dataset_folders = config[ "dataset_folders" ]
  output_folder = config[ "output_folder" ]

  # ===========================================================================
  args_dicts = []
  for window_scale in config[ "window_scales" ]:
    for criteria in config[ "criterias" ]:
      args_dict = {
        "criteria": criteria,
        "window_scale": window_scale,
        "jump_step": config[ "jump_step" ],
        "number_samples": config[ "number_samples" ],
        "rank": config[ "rank" ],
        "mode": config[ "imaging_mode" ],
        "saris_mode": config[ "saris_mode" ],
      }
      args_dicts.append( args_dict )

  # ===========================================================================
  if config[ "parallel" ]:
    log.debug("Calling parallel run!")
    parallel_run( dataset_folders, args_dicts, output_folder )
  else:
    log.debug("Calling single run!")
    single_run( dataset_folders, args_dicts, output_folder )

# ==============================================================================
# == Unit test
if __name__ == "__main__":
  parser = ArgumentParser( description="Log Level" )
  parser.add_argument(
    '--log',
    type = str,
    choices = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'],
    default = 'WARNING',
    help = "Set log level output to console"
  )
  cli_args = parser.parse_args()
  main( { "log_level": cli_args.log } )
