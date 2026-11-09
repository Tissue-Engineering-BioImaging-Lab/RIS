
from numpy import std, float32
from lib.log import Logger
from os.path import basename
# ==============================================================================
DEFAULT_NOISE_SD = 0.2
# ==============================================================================
# == Scalar, per-window counterpart to calculate_auto_roi.py's vectorized
# == _windowed_noise_floor_mask (same threshold, same raw-0-255-scale std
# == check). That vectorized version scores an entire grid at once via a
# == summed-area table and stays private to the sliding-window hot path it
# == was optimized for; lib.ai_mode scores one window per surviving segment
# == at a time, a small enough candidate set that a plain per-window check
# == is simpler and fast enough, so it gets its own importable function here
# == instead of forcing the vectorized grid version to serve both shapes.
# ==============================================================================
def is_window_above_noise_floor( window_, noise_floor_=DEFAULT_NOISE_SD ):
  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")

  return std( window_, ddof=0, dtype=float32 ) >= noise_floor_
# ==============================================================================
