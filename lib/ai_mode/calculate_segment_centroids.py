
from lib.log import Logger
from os.path import basename
from skimage.measure import regionprops

DEFAULT_MIN_AREA = 25

# ==============================================================================
def calculate_segment_centroids( instance_labels_, min_area_=DEFAULT_MIN_AREA ):
  '''
  Turns an instance-labeled mask (0 = background, 1..N = instance id) into a
  list of (row, col) centroids, one per surviving instance. Instances
  smaller than min_area_ pixels are dropped first - a segmenter run on
  textured microscopy images can otherwise yield many tiny, degenerate masks
  that would swamp downstream candidate scoring with noise.
  '''
  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")

  regions = regionprops( instance_labels_ )
  centroids = [ region.centroid for region in regions if region.area >= min_area_ ]

  log.debug(f"{len(centroids)} of {len(regions)} instances survived min_area={min_area_}")

  return centroids
# ==============================================================================
