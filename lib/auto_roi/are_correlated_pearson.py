
from numpy import abs
from skimage.measure import pearson_corr_coeff
from lib.log import Logger
from os.path import basename
# ==============================================================================
COR_THRESHOLD = 0.3
# ==============================================================================
def are_correlated_pearson( old_roi_, new_roi_ ):
  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")
  pcc, p_value =  pearson_corr_coeff( old_roi_, new_roi_ )
  return False if abs( pcc ) < COR_THRESHOLD else True