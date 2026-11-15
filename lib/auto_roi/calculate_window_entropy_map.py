import numpy as np
from scipy.special import entr
from typing import Optional

UINT8_BINS : int = 256
# ==============================================================================
def calculate_window_entropy_map(
  image_ : np.ndarray,
  rows_ : np.ndarray,
  cols_ : np.ndarray,
  window_size_x_ : int,
  window_size_y_ : int,
  band_mask_ : Optional[ np.ndarray ] = None,
) -> np.ndarray:

  """
  Shannon entropy (base 2) of every (row, col) window start in
  rows_ x cols_, from a sliding histogram instead of one bincount per
  window.

  For each row band the histogram of every image column is kept in a
  ( width, 256 ) table. Moving to the next band adds the entering rows and
  removes the leaving rows, so the cost per band is proportional to the
  step and not to the window height. A cumulative sum over the columns
  gives the histogram of every window of the band, and the entropy is
  evaluated on all of them at once.

  Bands without any True in band_mask_ still update the column table but
  skip the cumulative sum and the entropy, and are left at 0.0.

  Args:
    image_ (np.ndarray): 2D uint8 image (H, W)
    rows_ (np.ndarray): ascending integer row starts
    cols_ (np.ndarray): integer column starts
    window_size_x_ (int): window height in px
    window_size_y_ (int): window width in px
    band_mask_ (np.ndarray, optional): bool (len(rows_), len(cols_)),
      windows whose entropy is needed

  Returns:
    np.ndarray: float64 (len(rows_), len(cols_))

  Raises:
    AssertionError: If the image is not 2D uint8 or a window leaves it
  """

  assert image_.ndim == 2, "image_ must be a 2D array"
  assert image_.dtype == np.uint8, "image_ must be uint8"
  assert window_size_x_ >= 1 and window_size_y_ >= 1, "invalid window size"
  assert len( rows_ ) > 0 and len( cols_ ) > 0, "empty window grid"
  assert np.all( np.diff( rows_ ) > 0 ), "rows_ must be ascending"
  assert rows_[ 0 ] >= 0 and rows_[ -1 ] + window_size_x_ <= image_.shape[ 0 ], (
    "window rows leave the image"
  )
  assert cols_[ 0 ] >= 0 and cols_[ -1 ] + window_size_y_ <= image_.shape[ 1 ], (
    "window columns leave the image"
  )

  if band_mask_ is not None:
    assert band_mask_.shape == ( len( rows_ ), len( cols_ ) ), (
      "band_mask_ shape mismatch"
    )

  image_width : int = image_.shape[ 1 ]
  window_area : float = float( window_size_x_ * window_size_y_ )
  column_offsets : np.ndarray = (
    np.arange( image_width, dtype = np.int64 ) * UINT8_BINS
  )

  def _row_keys( first_row_ : int, last_row_ : int ) -> np.ndarray:
    return (
      image_[ first_row_ : last_row_ ].astype( np.int64 ) + column_offsets
    ).ravel( )

  column_histogram : np.ndarray = np.zeros(
    image_width * UINT8_BINS, dtype = np.int32
  )
  column_cumulative : np.ndarray = np.zeros(
    ( image_width + 1, UINT8_BINS ), dtype = np.int32
  )
  entropy_map : np.ndarray = np.zeros(
    ( len( rows_ ), len( cols_ ) ), dtype = np.float64
  )
  col_start : np.ndarray = np.asarray( cols_ )
  col_end : np.ndarray = col_start + window_size_y_
  previous_row : int = -1

  for band_index, row in enumerate( rows_ ):
    row : int = int( row )

    if previous_row < 0 or row - previous_row >= window_size_x_:
      column_histogram[ : ] = 0
      np.add.at( column_histogram, _row_keys( row, row + window_size_x_ ), 1 )
    else:
      np.add.at(
        column_histogram,
        _row_keys( previous_row + window_size_x_, row + window_size_x_ ),
        1,
      )
      np.subtract.at(
        column_histogram, _row_keys( previous_row, row ), 1
      )

    previous_row = row

    if band_mask_ is not None and not band_mask_[ band_index ].any( ):
      continue

    np.cumsum(
      column_histogram.reshape( image_width, UINT8_BINS ),
      axis = 0,
      out = column_cumulative[ 1 : ],
    )
    window_counts : np.ndarray = (
      column_cumulative[ col_end ] - column_cumulative[ col_start ]
    )
    entropy_map[ band_index ] = (
      entr( window_counts / window_area ).sum( axis = 1 ) / np.log( 2.0 )
    )

  assert entropy_map.shape == ( len( rows_ ), len( cols_ ) ), (
    "entropy map shape mismatch"
  )

  return entropy_map
# ==============================================================================
