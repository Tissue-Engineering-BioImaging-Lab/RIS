
from numpy import bincount, log2

UINT8_BINS = 256

# ==============================================================================
def calculate_image_entropy( window_ ):
  """
  Shannon entropy of the window's grayscale distribution, base 2.

  window_ is uint8, so its distribution has at most 256 distinct
  values: bincount() on the raw pixel values gives the exact per-value
  histogram in one linear, integer-indexed pass, with no need to first
  normalize the window to float32 and re-bin it through
  numpy.histogram's float bin-edge search. This is also more correct
  than the float-normalized approach it replaces: dividing by 255 and
  histogramming over 256 bins spanning [0, 1] does not align bin edges
  to the 256 distinct pixel values 1:1 (edges land at multiples of
  1/256, values at multiples of 1/255), so two adjacent intensities can
  fall into the same bin while another bin sits permanently empty.
  """
  histogram_counts = bincount( window_.reshape( -1 ), minlength = UINT8_BINS )
  nonzero_counts = histogram_counts[ histogram_counts > 0 ]
  prob_dist = nonzero_counts / histogram_counts.sum()
  image_entropy = -( prob_dist * log2( prob_dist ) ).sum()

  return image_entropy
# ==============================================================================
