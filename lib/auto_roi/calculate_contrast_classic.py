
from numpy import std, float32

UINT8_MAX = 255.0

# ==============================================================================
def calculate_contrast_classic( window_ ):
  """
  std(x/255) == std(x)/255, so the std is taken directly on the raw
  uint8 window (numpy accumulates in dtype=float32 regardless of the
  input dtype) instead of first allocating a full float32 copy of the
  window just to divide every pixel by 255 before reducing it.
  """
  contrast_classic = std( window_, ddof=0, dtype=float32 ) / UINT8_MAX

  return contrast_classic
# ==============================================================================
