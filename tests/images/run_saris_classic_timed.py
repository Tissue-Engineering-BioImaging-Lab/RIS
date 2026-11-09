"""Run RIS classic on the synthetic sets and record per-image run time."""

import argparse
import csv
import sys
from pathlib import Path
from time import perf_counter
from typing import Dict, List, Tuple

ROOT_DIR: Path = Path( __file__ ).resolve().parents[2]
if str( ROOT_DIR ) not in sys.path:
  sys.path.insert( 0, str( ROOT_DIR ) )

from lib.constants import Parameter_Constants
from lib.image_process import discover_images
from lib.log import Logger
from lib.processing.process_image_worker import process_image_worker

SYNTHETIC_DIR : Path = Path( __file__ ).resolve().parent / "synthetic"
RESULTS_DIR : Path = ROOT_DIR / "results" / "synthetic"
TIME_LABEL : str = "execution_time_ris_classic"
TIME_FILE_NAME : str = f"{TIME_LABEL}.csv"
COMBINED_FILE_NAME : str = f"{TIME_LABEL}_all_sets.csv"
NUMBER_SAMPLES : int = 5
JUMP_STEP : float = 0.02
TIME_COLUMNS : List[ str ] = [ "label", "image", "seconds", "status" ]
CONFIG_COLUMNS : List[ str ] = [
  "image_set",
  "ris_mode",
  "criteria",
  "rank",
  "window_scale",
  "number_samples",
  "jump_step",
  "imaging_mode",
  "overlap_centrality",
  "image_resolution_px",
  "roi_window_px",
]
# set_name : ( criteria, window_scale )
RUN_SETTINGS : Dict[ str, Tuple[ str, float ] ] = {
  "energy_spots" : ( Parameter_Constants.SIGNAL_ENERGY, 0.04 ),
  "contrast_fibres" : ( Parameter_Constants.CLASSIC_CONTRAST, 0.04 ),
  "entropy_substructures" : ( Parameter_Constants.SIGNAL_ENTROPY, 0.08 ),
}
# ==============================================================================
def build_params(
  criteria_ : str,
  window_scale_ : float,
) -> dict:

  """Build the RIS classic parameter dictionary for one set."""

  assert 0.0 < window_scale_ <= 1.0, "invalid window scale"

  params : dict = {
    "criteria" : criteria_,
    "window_scale" : window_scale_,
    "jump_step" : JUMP_STEP,
    "number_samples" : NUMBER_SAMPLES,
    "rank" : Parameter_Constants.RANK_HIHEST,
    "imaging_mode" : "Fluorescent",
    "ris_mode" : Parameter_Constants.RIS_MODE_CLASSIC,
  }

  return params
# ==============================================================================
def read_config_row(
  set_name_ : str,
  image_name_ : str,
  params_ : dict,
) -> List[ str ]:

  """
  Build the configuration columns for one image.

  Run parameters come from params_. The overlap centrality, resolution and
  ROI window size are read from the result CSV RIS wrote for that image.

  Args:
    set_name_ (str): Synthetic set folder name.
    image_name_ (str): Image file stem.
    params_ (dict): Parameters passed to RIS.

  Returns:
    list: Values in CONFIG_COLUMNS order.

  Raises:
    AssertionError: If the RIS result CSV for the image is missing.
  """

  result_path : Path = RESULTS_DIR / set_name_ / f"{image_name_}.csv"
  assert result_path.is_file(), f"missing RIS result CSV {result_path}"

  with open( result_path, newline = "" ) as handle:
    record : Dict[ str, str ] = next( csv.DictReader( handle ) )

  resolution : str = (
    f"{record[ 'input-image.original-resolution.width' ]}"
    f" x {record[ 'input-image.original-resolution.height' ]}"
  )
  roi_window : str = (
    f"{record[ 'roi #0.roi-resolution.width' ]}"
    f" x {record[ 'roi #0.roi-resolution.height' ]}"
  )

  return [
    set_name_,
    params_[ "ris_mode" ],
    params_[ "criteria" ],
    params_[ "rank" ],
    str( params_[ "window_scale" ] ),
    str( params_[ "number_samples" ] ),
    str( params_[ "jump_step" ] ),
    params_[ "imaging_mode" ],
    record[ "input-image.overlap-centrality" ],
    resolution,
    roi_window,
  ]
# ==============================================================================
def run_timed_set(
  set_name_ : str,
  criteria_ : str,
  window_scale_ : float,
) -> List[ Tuple[ str, str, float, str ] ]:

  """
  Process every image of one synthetic set sequentially and time each one.

  Each image is timed with perf_counter around the same call that
  process_image_worker makes in the batch pipeline. Images run one after
  the other in a single process, so timings do not compete for CPU.

  Args:
    set_name_ (str): Folder name under tests/images/synthetic/.
    criteria_ (str): RIS criteria option.
    window_scale_ (float): Window scale in (0, 1].

  Returns:
    list: ( label, image_name, seconds, status ) per image.

  Raises:
    AssertionError: If the input folder has no images.
  """

  image_list : List[ str ] = discover_images( str( SYNTHETIC_DIR / set_name_ ) )
  assert len( image_list ) > 0, f"no images found for {set_name_}"

  params : dict = build_params( criteria_, window_scale_ )
  output_dir : Path = RESULTS_DIR / set_name_
  output_dir.mkdir( parents = True, exist_ok = True )

  rows : List[ Tuple[ str, str, float, str ] ] = []

  for image_file in sorted( image_list ):
    image_name : str = Path( image_file ).stem
    start : float = perf_counter( )
    status, _, error_msg = process_image_worker(
      image_file,
      params,
      str( output_dir ),
    )
    seconds : float = perf_counter( ) - start
    rows.append( ( f"{TIME_LABEL}_{image_name}", image_name, seconds, status ) )
    if status == "error":
      Logger.get_logger( ).error( f"{image_name}: {error_msg}" )

  assert len( rows ) == len( image_list ), "row count mismatch"

  return rows
# ==============================================================================
def write_table(
  header_ : List[ str ],
  rows_ : List[ List[ str ] ],
  path_ : Path,
) -> Path:

  """Write rows with a header to a CSV file with LF line endings."""

  assert len( rows_ ) > 0, "no rows to save"
  assert all( len( row ) == len( header_ ) for row in rows_ ), "ragged rows"

  with open( path_, "w", newline = "" ) as handle:
    writer = csv.writer( handle, lineterminator = "\n" )
    writer.writerow( header_ )
    writer.writerows( rows_ )

  assert path_.is_file(), "table was not written"

  return path_
# ==============================================================================
def build_set_rows(
  set_name_ : str,
  time_rows_ : List[ Tuple[ str, str, float, str ] ],
) -> List[ List[ str ] ]:

  """Join time rows with the configuration columns of each image."""

  criteria, window_scale = RUN_SETTINGS[ set_name_ ]
  params : dict = build_params( criteria, window_scale )

  return [
    [ label, image_name, f"{seconds:.4f}", status ]
    + read_config_row( set_name_, image_name, params )
    for label, image_name, seconds, status in time_rows_
  ]
# ==============================================================================
def read_time_table(
  path_ : Path,
) -> List[ Tuple[ str, str, float, str ] ]:

  """Read the first four columns ( label, image, seconds, status )."""

  assert path_.is_file(), f"missing time table {path_}"

  with open( path_, newline = "" ) as handle:
    reader = csv.reader( handle )
    next( reader )
    return [ ( r[ 0 ], r[ 1 ], float( r[ 2 ] ), r[ 3 ] ) for r in reader if r ]
# ==============================================================================
def save_all_tables(
  set_names_ : List[ str ],
) -> Path:

  """
  Rewrite each set table with configuration columns and a combined table.

  Args:
    set_names_ (list): Sets whose time tables already exist on disk.

  Returns:
    Path: The combined CSV covering every set in set_names_.
  """

  header : List[ str ] = TIME_COLUMNS + CONFIG_COLUMNS
  combined : List[ List[ str ] ] = []

  for set_name in set_names_:
    table_path : Path = RESULTS_DIR / set_name / TIME_FILE_NAME
    rows : List[ List[ str ] ] = build_set_rows(
      set_name,
      read_time_table( table_path ),
    )
    write_table( header, rows, table_path )
    combined.extend( rows )

  return write_table( header, combined, RESULTS_DIR / COMBINED_FILE_NAME )
# ==============================================================================
def save_set_time_table(
  set_name_ : str,
  time_rows_ : List[ Tuple[ str, str, float, str ] ],
) -> Path:

  """Write the time table of one set with its configuration columns."""

  return write_table(
    TIME_COLUMNS + CONFIG_COLUMNS,
    build_set_rows( set_name_, time_rows_ ),
    RESULTS_DIR / set_name_ / TIME_FILE_NAME,
  )
# ==============================================================================
if __name__ == "__main__":
  parser : argparse.ArgumentParser = argparse.ArgumentParser( )
  parser.add_argument(
    "--only",
    nargs = "+",
    choices = list( RUN_SETTINGS ),
    default = list( RUN_SETTINGS ),
  )
  parser.add_argument(
    "--combine-only",
    action = "store_true",
    help = "Do not run RIS. Add configuration columns to existing tables.",
  )
  args : argparse.Namespace = parser.parse_args( )

  Logger.configure( name_ = "run_ris_classic_timed" )

  if not args.combine_only:
    for set_name in args.only:
      criteria, window_scale = RUN_SETTINGS[ set_name ]
      rows = run_timed_set( set_name, criteria, window_scale )
      table = save_set_time_table( set_name, rows )
      print( f"{set_name}: {len( rows )} images, saved {table}" )

  print( f"combined: {save_all_tables( list( RUN_SETTINGS ) )}" )
