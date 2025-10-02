
import numpy as np
# ==============================================================================
COR_THRESHOLD = 0.3
# ==============================================================================
def are_correlated_fft( old_roi_, new_roi_ ):

  old_roi_norm = (old_roi_ - np.mean(old_roi_)) / np.std(old_roi_)
  new_roi_norm = (new_roi_ - np.mean(new_roi_)) / np.std(new_roi_)

  correlation = np.fft.ifft2(
      np.fft.fft2( old_roi_norm ) * np.conj(np.fft.fft2( new_roi_norm ))
  ).real

  correlation = correlation / (old_roi_.shape[0] * old_roi_.shape[1])
  
  return False if np.abs( correlation ) < COR_THRESHOLD else True