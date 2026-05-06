
from numpy import histogram
from scipy.stats import entropy
from lib.log import Logger
from os.path import basename
from numpy import float32

UINT8_MAX = 255.0
UINT8_BINS = 256

# ==============================================================================
def calculate_image_entropy( window_ ):
  
  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")
  
  image_normalized = window_.astype( float32 ) / UINT8_MAX
  
  hist, _ = histogram(
    image_normalized.flatten(),
    bins=UINT8_BINS,
    range=(0, 1.0)
  )
  prob_dist = hist / hist.sum()
  image_entropy = entropy( prob_dist, base=2)

  return image_entropy