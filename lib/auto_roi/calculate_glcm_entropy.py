
import numpy as np
import skimage as ski
# ==============================================================================
def calculate_glcm_entropy( window_ ):
  # ! Substitute with our homemade method

  glcm = ski.feature.graycomatrix(
    window_,
    [1],
    [0, np.pi/4, np.pi/2, 3*np.pi/4],
    levels=256,
    symmetric=True
  )
  glcm_entropy = np.mean( ski.feature.graycoprops( glcm, 'entropy' ) )

  return glcm_entropy