
from numpy import pi, mean
from skimage.feature import graycoprops, graycomatrix
from lib.log import Logger
# ==============================================================================
def calculate_glcm_contrast( window_ ):
  # ! Substitute with our homemade method
  log = Logger.get_logger( )
  log.debug("Entering calculate_auto_roi")
  glcm = graycomatrix(
    window_,
    [1],
    [0, pi/4, pi/2, 3*pi/4],
    levels=256,
    symmetric=True
  )
  glcm_contrast = mean( graycoprops( glcm, 'contrast' ) )

  return glcm_contrast