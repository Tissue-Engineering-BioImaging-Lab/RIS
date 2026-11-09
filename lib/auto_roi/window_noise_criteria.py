
import numpy as np

# ==============================================================================
# ! Rose criterion - Why is set to 0.15 instead of 4 ? Great question. Because the standard deviation that we are using is the normalised RMS, that is the SDev devided by the bit-depth (8bit standard). Thus 4./255 = 0.01568 or simply 0.015
DEFEAULT_NOISE_SD = 0.015
# ==============================================================================
def window_noise_criteria(
    image_,
    rows_,
    cols_,
    window_size_x_,
    window_size_y_,
  ):
  """
  Vectorized population-std noise prefilter for every (row, col) window
  start in rows_ x cols_.

  Replaces calling numpy.std() once per candidate window (a python-level
  loop over R*C windows, each an O(window_size_x_*window_size_y_)
  reduction, with heavy re-work between overlapping windows) with a
  summed-area table (integral image) built once in O(H*W), from which
  every window's sum and sum-of-squares — and therefore its std — is
  read off in O(1). Exact for uint8 input: sums stay within int64, so
  there is no float accumulation error in the summed-area table itself.

  Returns:
    ndarray[bool] of shape (len(rows_), len(cols_)): True where the
    window's std is >= noise_floor_ (i.e. would NOT have been skipped
    by the original `if std(window) < noise_floor_: continue` check).
  """
  image_i64 = image_.astype( np.int64 )

  sum_table = np.zeros(
    ( image_.shape[0] + 1, image_.shape[1] + 1 ),
    dtype = np.int64
  )
  sum_table[ 1:, 1: ] = np.cumsum(
    np.cumsum( image_i64, axis = 0 ),
    axis = 1
  )

  sumsq_table = np.zeros(
    ( image_.shape[0] + 1, image_.shape[1] + 1 ),
    dtype = np.int64
  )
  sumsq_table[ 1:, 1: ] = np.cumsum(
    np.cumsum( image_i64 * image_i64, axis = 0 ),
    axis = 1
  )

  row_start, row_end = rows_, rows_ + window_size_x_
  col_start, col_end = cols_, cols_ + window_size_y_

  def _window_sums( table_ ):
    return (
      table_[ row_end[ :, None ], col_end[ None, : ] ]
      - table_[ row_start[ :, None ], col_end[ None, : ] ]
      - table_[ row_end[ :, None ], col_start[ None, : ] ]
      + table_[ row_start[ :, None ], col_start[ None, : ] ]
    )

  window_area = window_size_x_ * window_size_y_
  window_mean = _window_sums( sum_table ) / window_area
  window_variance = np.maximum(
    _window_sums( sumsq_table ) / window_area - window_mean ** 2,
    0.0,
  )
  window_std = np.sqrt( window_variance ).astype( np.float32 )

  return window_std >= DEFEAULT_NOISE_SD