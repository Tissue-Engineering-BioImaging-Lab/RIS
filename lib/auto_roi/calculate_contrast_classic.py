
import numpy as np

def calculate_contrast_classic( window_ ):

  contrast_classic = np.std( window_ )

  return contrast_classic