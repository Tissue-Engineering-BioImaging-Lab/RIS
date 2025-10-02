
import numpy as np
import scipy as sp

def calculate_image_entropy( window_ ):

  bins = 256
  histogram, _ = np.histogram(
    window_.ravel(),
    bins=bins,
    range=(0, bins)
  )
  prob_dist = histogram / histogram.sum()
  image_entropy = sp.stats.entropy( prob_dist, base=2)

  return image_entropy