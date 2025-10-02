
import numpy as np
import skimage as ski
# ==============================================================================
COR_THRESHOLD = 0.3
# ==============================================================================
def are_manders_overlap_coefficient( old_roi_, new_roi_ ):
  
  moc = ski.measure.manders_coloc_coeff( old_roi_, new_roi_ )
  return False if np.abs( moc ) < COR_THRESHOLD else True