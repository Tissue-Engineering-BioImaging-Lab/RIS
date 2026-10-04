
import lib as lib
from lib.log import Logger
from os.path import basename
from numpy import arange
from skimage.util import view_as_windows

# ==============================================================================
def fill_remaining_rois(
    image_,
    existing_rois_,
    window_size_,
    jump_step_,
    criteria_function_,
    rank_,
    num_needed_,
  ):
  '''
  Guarantees lib.ai_mode can return the number of ROIs the user asked for
  even when segmentation surfaces fewer non-overlapping candidates than
  number_samples. Builds classic sliding-window grid candidates (the same
  mechanism lib.auto_roi.calculate_auto_roi uses), discards any position
  that overlaps an already-chosen ROI in existing_rois_ (lib.auto_roi.
  intercept), scores the survivors with the same criteria_function_ used for
  the segmentation-guided candidates, and keeps the best num_needed_
  non-overlapping windows via lib.auto_roi.remove_correlated_roi.

  Only ever adds ROIs; never removes or re-scores anything already in
  existing_rois_. Returns just the newly-added ROIs (caller merges), as an
  empty dict if nothing new survives.
  '''
  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")

  window_size_x, window_size_y = window_size_[ 0 ], window_size_[ 1 ]
  jump_step_x, jump_step_y = jump_step_[ 0 ], jump_step_[ 1 ]

  windows = view_as_windows( image_, ( window_size_x, window_size_y ) )
  rows = arange( 0, windows.shape[0], jump_step_x )
  cols = arange( 0, windows.shape[1], jump_step_y )

  existing_keys = list( existing_rois_.keys() )

  grid_candidates = { }
  for row in rows:
    for col in cols:
      row, col = int( row ), int( col )

      if any(
        lib.auto_roi.intercept( ( row, col ), existing_key, window_size_x )
        for existing_key in existing_keys
      ):
        continue

      window_roi = windows[ row, col ]

      if not lib.auto_roi.is_window_above_noise_floor( window_roi ):
        continue

      grid_candidates[ ( row, col ) ] = [ criteria_function_( window_roi ), window_roi ]

  if not grid_candidates:
    log.debug( "No grid fallback candidates survived noise filtering / overlap exclusion" )
    return { }

  new_rois = lib.auto_roi.remove_correlated_roi( grid_candidates, rank_, num_needed_ )

  log.debug( f"Grid fallback filled {len(new_rois)} / {num_needed_} missing ROI(s)" )

  return new_rois
# ==============================================================================
