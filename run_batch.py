
from os import environ
from pathlib import Path
from argparse import ArgumentParser
import logging as logging
import tqdm as tqdm
from lib.log import Logger
from lib.constants import Parameter_Constants
from lib.image_process import discover_images
from lib.processing import process_images_parallel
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
# ==============================================================================
def parse_args():
  parser = ArgumentParser(
    description = "Headless batch Auto-ROI processing (core computation Docker image)"
  )
  parser.add_argument(
    "--input", type = str,
    default = environ.get( "AUTO_ROI_INPUT_DIR", "/app/input" ),
    help = "Folder containing input images",
  )
  parser.add_argument(
    "--output", type = str,
    default = environ.get( "AUTO_ROI_OUTPUT_DIR", "/app/output" ),
    help = "Folder where results are written",
  )
  parser.add_argument(
    "--criteria", type = str,
    default = Parameter_Constants.CLASSIC_CONTRAST,
    choices = Parameter_Constants.CRITERIA_OPTIONS,
  )
  parser.add_argument(
    "--window-scale", type = float,
    default = Parameter_Constants.WINDOW_SCALE_DEFAULT,
  )
  parser.add_argument( "--jump-step", type = float, default = 0.02 )
  parser.add_argument(
    "--number-samples", type = int,
    default = Parameter_Constants.NUM_SAMPLES_DEFAULT,
  )
  parser.add_argument(
    "--rank", type = str,
    default = Parameter_Constants.RANK_HIHEST,
    choices = Parameter_Constants.RANK_OPTIONS,
  )
  parser.add_argument( "--mode", type = str, default = "Fluorescent" )
  parser.add_argument(
    "--saris-mode", type = str,
    default = Parameter_Constants.SARIS_MODE_DEFAULT,
    choices = Parameter_Constants.SARIS_MODE_OPTIONS,
    help = "ROI-selection engine: 'classic' (sliding-window) or 'ai-mode' (segmentation-guided)",
  )
  parser.add_argument(
    "--log", type = str, default = "INFO",
    choices = [ "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL" ],
  )
  return parser.parse_args()
# ==============================================================================
def main():
  args = parse_args()

  log_level_ = getattr( logging, args.log.upper(), logging.INFO )
  Logger.configure( name_ = "run_batch", level_ = log_level_ )
  log = Logger.get_logger()

  image_list = discover_images( args.input )

  if not image_list:
    log.error( f"No supported images found in {args.input}" )
    Logger.flush_all()
    raise SystemExit( 1 )

  Path( args.output ).mkdir( parents = True, exist_ok = True )

  params = {
    "criteria": args.criteria,
    "window_scale": args.window_scale,
    "jump_step": args.jump_step,
    "number_samples": args.number_samples,
    "rank": args.rank,
    "imaging_mode": args.mode,
    "saris_mode": args.saris_mode,
  }

  log.info( f"Processing {len( image_list )} image(s) from {args.input} into {args.output}" )
  log.info( f"Parameters: {params}" )
  Logger.flush_all()

  progress_bar = tqdm.tqdm( total = len( image_list ), desc = "Images" )

  def on_progress( completed_count_, image_file_, status_, error_msg_ ):
    if status_ == "error":
      log.warning( f"Failed to process {image_file_}: {error_msg_}" )
      Logger.flush_all()
    progress_bar.update( 1 )

  result = process_images_parallel(
    image_list,
    params,
    args.output,
    progress_callback_ = on_progress,
  )

  progress_bar.close()

  success_count = result[ "processed" ] - len( result[ "errors" ] )
  log.info( f"Finished: {success_count} / {result[ 'processed' ]} succeeded." )
  Logger.flush_all()

  if result[ "errors" ]:
    for image_file, error_msg in result[ "errors" ]:
      log.error( f"{image_file}: {error_msg}" )
    Logger.flush_all()
    raise SystemExit( 1 )
# ==============================================================================
if __name__ == "__main__":
  main()
