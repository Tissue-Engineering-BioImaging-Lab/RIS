
from json import dump
from pandas import DataFrame
from lib.log import Logger
from lib.misc.generate_pdf import generate_pdf
from os.path import basename

# ==============================================================================
def _flatten_metadata( metadata_, parent_key_="" ):
  '''
  Recursively flattens the nested metadata dict (input-image / roi #N
  sections, each themselves containing nested resolution sub-dicts) into
  a single level of dot-separated keys, e.g. "input-image.window-scale",
  "roi #0.roi-resolution.width" - the shape a one-row CSV needs.
  '''
  flattened = { }
  for key, value in metadata_.items():
    flat_key = f"{parent_key_}.{key}" if parent_key_ else key
    if isinstance( value, dict ):
      flattened.update( _flatten_metadata( value, flat_key ) )
    else:
      flattened[ flat_key ] = value
  return flattened
# ==============================================================================
def save_roi_metadata( metadata_, json_output_filename_, csv_output_filename_, pdf_output_filename_ ):
  '''
  Single source of truth for writing a processing run's metadata report,
  shared by calculate_auto_roi.py and calculate_sam_auto_roi.py so both
  engines report metadata identically. Saves the same metadata_ dict as
  JSON (full nested structure), as a flattened one-row CSV, and
  summarized as a human-readable PDF (generate_pdf).
  '''
  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")

  with open( json_output_filename_, "w" ) as file:
    dump( metadata_, file, indent=2 )

  flattened_metadata = _flatten_metadata( metadata_ )
  DataFrame( [ flattened_metadata ] ).to_csv( csv_output_filename_, index=False )

  generate_pdf( metadata_, pdf_output_filename_ )
# ==============================================================================
