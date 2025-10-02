
import numpy as np
# ==============================================================================
INTERCEPT_THRESHOLD = np.sqrt(2)
# ==============================================================================
def intercept( old_roi_, new_roi_, roi_size_ ):

  old_roi = np.array( [old_roi_[0], old_roi_[1]] )
  new_roi = np.array( [new_roi_[0], new_roi_[1]] )

  distance = np.sqrt( (old_roi[0] - new_roi[0])**2 + (old_roi[1] - new_roi[1])**2 )

  return True if distance < roi_size_*INTERCEPT_THRESHOLD else False