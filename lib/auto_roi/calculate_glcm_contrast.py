
import skimage as ski
import numpy as np
# ==============================================================================
def calculate_glcm_contrast( window_ ):
  # ! Substitute with our homemade method

  glcm = ski.feature.graycomatrix(
    window_,
    [1],
    [0, np.pi/4, np.pi/2, 3*np.pi/4],
    levels=256,
    symmetric=True
  )
  glcm_contrast = np.mean( ski.feature.graycoprops( glcm, 'contrast' ) )

  return glcm_contrast