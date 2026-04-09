
from numpy import histogram
from scipy.stats import entropy
from lib.log import Logger
from os.path import basename
# ==============================================================================
def calculate_image_entropy( window_ ):
  
  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")
  
  bins = 256
  hist, _ = histogram(
    window_.flatten(),
    bins=bins,
    range=(0, bins)
  )
  prob_dist = hist / hist.sum()
  image_entropy = entropy( prob_dist, base=2)

  return image_entropy