
from numpy import std, float32
from lib.log import Logger

UINT8_MAX = 255.0

# ==============================================================================
def calculate_contrast_classic( window_ ):
  log = Logger.get_logger( )
  log.debug("Entering calculate_auto_roi")
  image_normalized = window_.astype( float32 ) / UINT8_MAX
  contrast_classic = std( image_normalized, ddof=0, dtype=float32 )

  return contrast_classic
# ==============================================================================