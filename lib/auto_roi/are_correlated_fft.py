
from numpy import (
  mean,
  std,
  abs,
  conj,
)
from numpy.fft import (
  fft2,
  ifft2
)
from lib.log import Logger
from os.path import basename
# ==============================================================================
COR_THRESHOLD = 0.3
# ==============================================================================
def are_correlated_fft( old_roi_, new_roi_ ):
  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")
  old_roi_norm = (old_roi_ - mean(old_roi_)) / std(old_roi_)
  new_roi_norm = (new_roi_ - mean(new_roi_)) / std(new_roi_)

  correlation = ifft2(
    fft2( old_roi_norm ) * conj(fft2( new_roi_norm ))
  ).real

  correlation = correlation / (old_roi_.shape[0] * old_roi_.shape[1])

  correlation_peak = abs( correlation ).max()

  return False if correlation_peak < COR_THRESHOLD else True