"""Run RIS classic or RIS ai on the human assay images and record status and time."""

import argparse
import csv
import resource
import sys
from pathlib import Path
from time import perf_counter
from typing import Dict, List, Tuple

from PIL import Image

ROOT_DIR: Path = Path( __file__ ).resolve().parents[2]
if str( ROOT_DIR ) not in sys.path:
  sys.path.insert( 0, str( ROOT_DIR ) )

from lib.constants import Parameter_Constants
from lib.image_process import discover_images
from lib.log import Logger
from lib.processing.process_image_worker import process_image_worker

DATASET_DIR : Path = (
  Path( __file__ ).resolve().parent
  / "human-saris_assay"
  / "dataset"
)
RESULTS_DIRS : Dict[ str, Path ] = {
  Parameter_Constants.RIS_MODE_CLASSIC : (
    ROOT_DIR / "results" / "human-v-saris_saris-results"
  ),
  Parameter_Constants.RIS_MODE_AI : (
    ROOT_DIR / "results" / "human-v-ris_ris-ai-results"
  ),
}
FILE_TAGS : Dict[ str, str ] = {
  Parameter_Constants.RIS_MODE_CLASSIC : Parameter_Constants.RIS_FILE_TAG_CLASSIC,
  Parameter_Constants.RIS_MODE_AI : Parameter_Constants.RIS_FILE_TAG_AI,
}
AI_TILE_SHAPE : Tuple[ int, int ] = ( 384, 384 )
AI_HALO : Tuple[ int, int ] = ( 64, 64 )
SMALLEST_DIMENSION_PX : int = 14276
NUMBER_SAMPLES : int = 5
DEFAULT_JUMP_STEP : float = 0.02
MEMORY_LIMIT_GB : float = 26.0
TIME_COLUMNS : List[ str ] = [
  "set",
  "image",
  "criteria",
  "window_side_px",
  "window_scale",
  "jump_step",
  "seconds",
  "status",
  "error",
]
# set_name : ( input folder, criteria, window side in px )
RUN_SETTINGS : Dict[ str, Tuple[ str, str, int ] ] = {
  "contrast" : (
    "images_phalloidin", Parameter_Constants.CLASSIC_CONTRAST, 60
  ),
  "energy" : (
    "images_dapi", Parameter_Constants.SIGNAL_ENERGY, 300
  ),
  "entropy" : (
    "images_mtdr", Parameter_Constants.SIGNAL_ENTROPY, 800
  ),
}
# ==============================================================================
def build_params(
  criteria_ : str,
  window_scale_ : float,
  jump_step_ : float = DEFAULT_JUMP_STEP,
  ris_mode_ : str = Parameter_Constants.RIS_MODE_CLASSIC,
) -> dict:

  """Build the RIS parameter dictionary for one set and one engine."""

  assert ris_mode_ in Parameter_Constants.RIS_MODE_OPTIONS, "unknown mode"

  assert 0.0 < window_scale_ <= 1.0, "invalid window scale"
  assert 0.0 < jump_step_ <= 1.0, "invalid jump step"

  params : dict = {
    "criteria" : criteria_,
    "window_scale" : window_scale_,
    "jump_step" : jump_step_,
    "number_samples" : NUMBER_SAMPLES,
    "rank" : Parameter_Constants.RANK_HIHEST,
    "imaging_mode" : "Fluorescent",
    "ris_mode" : ris_mode_,
  }

  if ris_mode_ == Parameter_Constants.RIS_MODE_AI:
    params[ "tile_shape" ] = AI_TILE_SHAPE
    params[ "halo" ] = AI_HALO

  return params
# ==============================================================================
def run_set(
  set_name_ : str,
  jump_step_ : float,
  limit_ : int,
  writer_ : csv.writer,
  index_ : int = -1,
  handle_ = None,
  ris_mode_ : str = Parameter_Constants.RIS_MODE_CLASSIC,
) -> int:

  """Process the images of one set sequentially and log one row each."""

  folder, criteria, side_px = RUN_SETTINGS[ set_name_ ]
  window_scale : float = side_px / SMALLEST_DIMENSION_PX
  image_list : List[ str ] = sorted(
    discover_images( str( DATASET_DIR / folder ) )
  )
  assert len( image_list ) > 0, f"no images found for {set_name_}"

  if limit_ > 0:
    image_list = image_list[ :limit_ ]

  if index_ >= 0:
    image_list = [ image_list[ index_ ] ]

  params : dict = build_params(
    criteria, window_scale, jump_step_, ris_mode_
  )
  output_dir : Path = RESULTS_DIRS[ ris_mode_ ] / set_name_
  output_dir.mkdir( parents = True, exist_ok = True )

  error_count : int = 0

  for image_file in image_list:
    start : float = perf_counter( )
    status, _, error_msg = process_image_worker(
      image_file,
      params,
      str( output_dir ),
    )
    seconds : float = perf_counter( ) - start
    stem : str = Path( image_file ).stem
    if status == "success" and not (
      output_dir / f"{stem}_{FILE_TAGS[ ris_mode_ ]}.csv"
    ).is_file( ):
      status, error_msg = "error", "no output csv produced"
    error_count += int( status == "error" )

    writer_.writerow( [
      set_name_,
      Path( image_file ).stem,
      criteria,
      side_px,
      window_scale,
      jump_step_,
      f"{seconds:.1f}",
      status,
      "" if error_msg is None else error_msg,
    ] )
    if handle_ is not None:
      handle_.flush( )
    print( f"{set_name_} {Path( image_file ).stem} {status} {seconds:.1f}s",
           flush = True )

  return error_count
# ==============================================================================
def main( ) -> int:

  """Entry point: run the requested sets and write the time table."""

  parser = argparse.ArgumentParser( )
  parser.add_argument(
    "--sets", nargs = "+", default = list( RUN_SETTINGS ),
    choices = list( RUN_SETTINGS ),
  )
  parser.add_argument( "--jump-step", type = float, default = DEFAULT_JUMP_STEP )
  parser.add_argument( "--limit", type = int, default = 0 )
  parser.add_argument( "--index", type = int, default = -1 )
  parser.add_argument(
    "--mode", default = Parameter_Constants.RIS_MODE_CLASSIC,
    choices = Parameter_Constants.RIS_MODE_OPTIONS,
  )
  parser.add_argument( "--table", type = str, default = "run_status.csv" )
  args = parser.parse_args( )

  Image.MAX_IMAGE_PIXELS = None
  memory_bytes : int = int( MEMORY_LIMIT_GB * 1024 ** 3 )
  resource.setrlimit( resource.RLIMIT_AS, ( memory_bytes, memory_bytes ) )

  Logger.configure( name_ = "run_human_images" )
  results_dir : Path = RESULTS_DIRS[ args.mode ]
  results_dir.mkdir( parents = True, exist_ok = True )

  total_errors : int = 0
  with open( results_dir / args.table, "a", newline = "" ) as handle:
    writer = csv.writer( handle, lineterminator = "\n" )
    if handle.tell( ) == 0:
      writer.writerow( TIME_COLUMNS )
    for set_name in args.sets:
      total_errors += run_set(
        set_name, args.jump_step, args.limit, writer, args.index, handle,
        args.mode,
      )
      handle.flush( )

  Logger.flush_all( )

  return total_errors
# ==============================================================================
if __name__ == "__main__":
  sys.exit( min( main( ), 1 ) )
