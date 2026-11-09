
from numpy import pi, mean
from skimage.feature import graycoprops, graycomatrix
from lib.log import Logger
from os.path import basename
# ==============================================================================
def calculate_glcm_energy( window_ ):
  # ! Substitute with our homemade method
  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")
  glcm = graycomatrix(
    window_,
    [1],
    [0, pi/4, pi/2, 3*pi/4],
    levels=256,
    symmetric=True
  )
  glcm_energy = mean( graycoprops( glcm, 'energy' ) )

  return glcm_energy