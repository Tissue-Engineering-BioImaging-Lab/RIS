
import numpy as np
import skimage as ski
# ==============================================================================
COR_THRESHOLD = 0.3
# ==============================================================================
def are_correlated_pearson( old_roi_, new_roi_ ):
  pcc, p_value =  ski.measure.pearson_corr_coeff( old_roi_, new_roi_ )
  return False if np.abs( pcc ) < COR_THRESHOLD else True