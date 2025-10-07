
import numpy as np

def calculate_contrast_classic( window_ ):

  contrast_classic = np.std( window_, ddof=0, dtype=np.float32 )

  return contrast_classic