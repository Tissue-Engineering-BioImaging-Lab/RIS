import numpy as np
from numpy import sqrt
# ==============================================================================
INTERCEPT_THRESHOLD = sqrt(2)
# ==============================================================================
def intercept( old_roi_, new_roi_, roi_size_ ):
  """
  True when two ROI origins are closer than roi_size_*sqrt(2).

  Pure scalar arithmetic: no logging and no array allocation per call, so
  it stays cheap when it is called once per pair.
  """
  delta_row = old_roi_[0] - new_roi_[0]
  delta_col = old_roi_[1] - new_roi_[1]

  distance = sqrt( delta_row**2 + delta_col**2 )

  return True if distance < roi_size_*INTERCEPT_THRESHOLD else False
# ==============================================================================
def intercept_mask( anchor_, rows_, cols_, roi_size_ ):
  """
  Vectorized intercept: boolean mask of the candidates (rows_, cols_) that
  intercept anchor_.

  Uses the same distance formula and threshold as intercept, applied to a
  whole candidate array in one numpy call instead of one Python call per
  candidate, so the elementwise result is identical.

  Args:
    anchor_ (tuple): (row, col) of the retained ROI
    rows_ (np.ndarray): candidate rows, shape (N,)
    cols_ (np.ndarray): candidate cols, shape (N,)
    roi_size_ (int): ROI side in px

  Returns:
    np.ndarray: bool mask of shape (N,)
  """
  assert rows_.shape == cols_.shape, "rows_ and cols_ must have the same shape"

  delta_row = rows_ - anchor_[0]
  delta_col = cols_ - anchor_[1]

  mask = sqrt( delta_row**2 + delta_col**2 ) < roi_size_*INTERCEPT_THRESHOLD

  assert mask.shape == rows_.shape, "mask shape mismatch"

  return mask
