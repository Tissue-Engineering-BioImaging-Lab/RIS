
from lib.log import Logger
from os.path import basename

# ==============================================================================
def calculate_roi_from_centroid( centroid_, window_size_, image_shape_ ):
  '''
  Converts a (row, col) centroid into a clipped top-left window coordinate
  that keeps a window_size_ = (window_size_x, window_size_y) window fully
  inside image_shape_. Mirrors the bound view_as_windows implicitly
  guarantees for the sliding-window path: valid top-left rows/cols run from
  0 to image_dim - window_dim, inclusive. After clipping near an edge the
  window is no longer centered on the centroid - an accepted tradeoff.
  '''
  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")

  window_size_x, window_size_y = window_size_[ 0 ], window_size_[ 1 ]
  max_row = image_shape_[ 0 ] - window_size_x
  max_col = image_shape_[ 1 ] - window_size_y

  row = int( round( centroid_[ 0 ] - window_size_x / 2 ) )
  col = int( round( centroid_[ 1 ] - window_size_y / 2 ) )

  row = min( max( row, 0 ), max_row )
  col = min( max( col, 0 ), max_col )

  return ( row, col )
# ==============================================================================
