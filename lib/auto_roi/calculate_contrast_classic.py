
from numpy import std, float32
from lib.log import Logger
# ==============================================================================
def calculate_contrast_classic( window_ ):
  log = Logger.get_logger( )
  log.debug("Entering calculate_auto_roi")
  contrast_classic = std( window_, ddof=0, dtype=float32 )

  return contrast_classic
# ==============================================================================