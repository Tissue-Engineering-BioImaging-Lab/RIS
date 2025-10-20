
from numpy import abs
from skimage.measure import manders_coloc_coeff
from lib.log import Logger
from os.path import basename
# ==============================================================================
COR_THRESHOLD = 0.3
# ==============================================================================
def are_manders_overlap_coefficient( old_roi_, new_roi_ ):
  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")
  moc = manders_coloc_coeff( old_roi_, new_roi_ )
  return False if abs( moc ) < COR_THRESHOLD else True