
from numpy import mean, float32

UINT8_MAX = 255.0

# ==============================================================================
def calculate_image_energy( window_ ):
  """
  mean((x/255)**2) == mean(x**2)/255**2, so the division by 255 is
  deferred to a single scalar op on the reduced mean instead of an
  elementwise pass over the whole window before squaring it.
  """
  squared_window = window_.astype( float32 ) ** 2
  image_energy = mean( squared_window ) / ( UINT8_MAX ** 2 )

  return image_energy
# ==============================================================================
