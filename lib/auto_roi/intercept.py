
from numpy import (
  sqrt,
  array
)
from lib.log import Logger
from os.path import basename
# ==============================================================================
INTERCEPT_THRESHOLD = sqrt(2)
# ==============================================================================
def intercept( old_roi_, new_roi_, roi_size_ ):
  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")
  old_roi = array( [old_roi_[0], old_roi_[1]] )
  new_roi = array( [new_roi_[0], new_roi_[1]] )

  distance = sqrt( (old_roi[0] - new_roi[0])**2 + (old_roi[1] - new_roi[1])**2 )

  return True if distance < roi_size_*INTERCEPT_THRESHOLD else False