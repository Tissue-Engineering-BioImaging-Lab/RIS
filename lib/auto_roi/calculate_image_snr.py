
import numpy as np

def calculate_image_snr( window_ ):

  avg_int = np.mean( window_ )
  std_int = np.std( window_ )

  image_snr = float( avg_int**2 /std_int**2 ) if std_int != 0.0 else 0.0

  return image_snr