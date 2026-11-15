"""Time RIS-classic and RIS-ai on the synthetic image classes, sequentially."""

import argparse
import csv
import sys
from pathlib import Path
from statistics import mean, stdev
from time import perf_counter
from typing import Dict, List, Tuple

ROOT_DIR : Path = Path( __file__ ).resolve().parents[ 2 ]
if str( ROOT_DIR ) not in sys.path:
  sys.path.insert( 0, str( ROOT_DIR ) )

from lib.constants import Parameter_Constants
from lib.image_process import discover_images
from lib.log import Logger
from lib.processing.process_image_worker import process_image_worker

IMAGE_DIR : Path = Path( __file__ ).resolve().parent / "synthetic_images"
RESULTS_DIR : Path = ROOT_DIR / "results" / "synthetic_images_12_nov"
NUMBER_SAMPLES : int = 8
RANK : str = Parameter_Constants.RANK_HIHEST
MODES : List[ str ] = [
  Parameter_Constants.RIS_MODE_CLASSIC,
  Parameter_Constants.RIS_MODE_AI,
]
MODE_FOLDER : Dict[ str, str ] = {
  Parameter_Constants.RIS_MODE_CLASSIC : "results_ris_classic",
  Parameter_Constants.RIS_MODE_AI : "results_ris_ai-mode",
}
MODE_TAG : Dict[ str, str ] = {
  Parameter_Constants.RIS_MODE_CLASSIC : Parameter_Constants.RIS_FILE_TAG_CLASSIC,
  Parameter_Constants.RIS_MODE_AI : Parameter_Constants.RIS_FILE_TAG_AI,
}
# class : ( criteria, window scale, jump step )
# jump step 0.05 on the 2 % window rounds the stride to 1 px; 0.02 rounds to
# 0 px and the window grid cannot be built.
CLASS_SETTINGS : Dict[ str, Tuple[ str, float, float ] ] = {
  "contrast" : ( Parameter_Constants.CLASSIC_CONTRAST, 0.02, 0.05 ),
  "energy" : ( Parameter_Constants.SIGNAL_ENERGY, 0.06, 0.02 ),
  "entropy" : ( Parameter_Constants.SIGNAL_ENTROPY, 0.1, 0.02 ),
}
PER_IMAGE_COLUMNS : List[ str ] = [ "mode", "class", "image", "seconds", "status" ]
SUMMARY_COLUMNS : List[ str ] = [
  "mode", "class", "n", "mean_s", "sd_s", "min_s", "max_s"
]
# ==============================================================================
def build_params(
  criteria_ : str,
  window_scale_ : float,
  jump_step_ : float,
  ris_mode_ : str,
) -> dict:

  """Parameter dictionary shared by both engines."""

  assert criteria_ in Parameter_Constants.CRITERIA_OPTIONS, "unknown criteria"
  assert 0.0 < window_scale_ <= 1.0, "invalid window scale"
  assert 0.0 < jump_step_ <= 1.0, "invalid jump step"
  assert ris_mode_ in Parameter_Constants.RIS_MODE_OPTIONS, "unknown RIS mode"

  params : dict = {
    "criteria" : criteria_,
    "window_scale" : window_scale_,
    "jump_step" : jump_step_,
    "number_samples" : NUMBER_SAMPLES,
    "rank" : RANK,
    "mode" : "fluorescent",
    "ris_mode" : ris_mode_,
  }

  assert len( params ) == 7, "parameter dictionary incomplete"

  return params
# ==============================================================================
def did_produce_output(
  output_dir_ : Path,
  image_file_ : str,
  tag_ : str,
) -> bool:

  """auto_roi swallows exceptions, so success is the presence of the csv."""

  assert output_dir_.is_dir( ), "output directory missing"

  stem : str = Path( image_file_ ).stem
  produced : bool = ( output_dir_ / f"{stem}_{tag_}.csv" ).is_file( )

  return produced
# ==============================================================================
def run_class(
  class_name_ : str,
  ris_mode_ : str,
  limit_ : int,
  writer_,
  handle_,
) -> List[ float ]:

  """Process one class with one engine and log one row per image."""

  assert class_name_ in CLASS_SETTINGS, "unknown class"

  criteria, window_scale, jump_step = CLASS_SETTINGS[ class_name_ ]
  image_list : List[ str ] = sorted(
    discover_images( str( IMAGE_DIR / class_name_ ) )
  )
  assert len( image_list ) > 0, f"no images found for {class_name_}"

  if limit_ > 0:
    image_list = image_list[ :limit_ ]

  params : dict = build_params( criteria, window_scale, jump_step, ris_mode_ )
  output_dir : Path = RESULTS_DIR / class_name_ / MODE_FOLDER[ ris_mode_ ]
  output_dir.mkdir( parents = True, exist_ok = True )
  tag : str = MODE_TAG[ ris_mode_ ]
  seconds_list : List[ float ] = [ ]

  for image_file in image_list:
    start : float = perf_counter( )
    status, _, error_msg = process_image_worker(
      image_file, params, str( output_dir )
    )
    seconds : float = perf_counter( ) - start

    if status == "success" and not did_produce_output(
      output_dir, image_file, tag
    ):
      status = "error"
      error_msg = "no output csv produced"

    if status == "success":
      seconds_list.append( seconds )

    writer_.writerow( [
      ris_mode_, class_name_, Path( image_file ).name,
      f"{seconds:.3f}", status,
    ] )
    handle_.flush( )
    print(
      f"{ris_mode_} {class_name_} {Path( image_file ).name} "
      f"{seconds:.2f}s {status} {error_msg or ''}",
      flush = True,
    )

  return seconds_list
# ==============================================================================
def write_summary(
  class_name_ : str,
  rows_ : List[ List ],
) -> None:

  """Write n, mean, SD, min and max per mode for one class."""

  assert len( rows_ ) > 0, "no summary rows"

  summary_path : Path = RESULTS_DIR / class_name_ / "timing_summary.csv"

  with open( summary_path, "w", newline = "" ) as handle:
    writer = csv.writer( handle, lineterminator = "\n" )
    writer.writerow( SUMMARY_COLUMNS )
    writer.writerows( rows_ )

  assert summary_path.is_file( ), "summary not written"
# ==============================================================================
def main( ) -> int:

  """Run every class with RIS-classic then RIS-ai and write the tables."""

  parser = argparse.ArgumentParser( )
  parser.add_argument(
    "--classes", nargs = "+", default = list( CLASS_SETTINGS ),
    choices = list( CLASS_SETTINGS ),
  )
  parser.add_argument( "--limit", type = int, default = 0 )
  args = parser.parse_args( )

  Logger.configure( name_ = "run_timing_synthetic" )
  RESULTS_DIR.mkdir( parents = True, exist_ok = True )
  error_count : int = 0

  for class_name in args.classes:
    class_dir : Path = RESULTS_DIR / class_name
    class_dir.mkdir( parents = True, exist_ok = True )
    summary_rows : List[ List ] = [ ]

    with open( class_dir / "timing_per_image.csv", "w", newline = "" ) as handle:
      writer = csv.writer( handle, lineterminator = "\n" )
      writer.writerow( PER_IMAGE_COLUMNS )

      for ris_mode in MODES:
        seconds_list = run_class(
          class_name, ris_mode, args.limit, writer, handle
        )
        error_count += int( len( seconds_list ) == 0 )

        if len( seconds_list ) > 0:
          summary_rows.append( [
            ris_mode, class_name, len( seconds_list ),
            f"{mean( seconds_list ):.2f}",
            f"{stdev( seconds_list ) if len( seconds_list ) > 1 else 0.0:.2f}",
            f"{min( seconds_list ):.3f}",
            f"{max( seconds_list ):.3f}",
          ] )

    if len( summary_rows ) > 0:
      write_summary( class_name, summary_rows )

  Logger.flush_all( )

  return error_count
# ==============================================================================
if __name__ == "__main__":
  sys.exit( min( main( ), 1 ) )
