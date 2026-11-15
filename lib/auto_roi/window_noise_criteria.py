
import numpy as np
from scipy.ndimage import convolve
from skimage.filters import threshold_otsu

# ==============================================================================
# Rose criterion (Rose 1948; Bushberg et al. 2012): a feature is detectable
# when ( mean_signal - mean_background ) / sigma_noise >= 5.
DEFAULT_ROSE_FACTOR : float = 5.0
# Immerkaer (1996) noise-estimation mask.
IMMERKAER_MASK : np.ndarray = np.array(
  [ [ 1, -2, 1 ], [ -2, 4, -2 ], [ 1, -2, 1 ] ],
  dtype = np.float64,
)
# ==============================================================================
def estimate_noise_sigma( image_ ):
  """
  Noise standard deviation of a graylevel image, in raw intensity units,
  by the Laplacian estimator of Immerkaer (1996).

  Args:
    image_ (np.ndarray): 2D graylevel image (H, W), H and W >= 3

  Returns:
    float: estimated sigma of additive noise (>= 0.0)
  """
  assert image_.ndim == 2, "image_ must be 2D"
  assert min( image_.shape ) >= 3, "image_ must be at least 3x3"

  response : np.ndarray = convolve(
    image_.astype( np.float64 ), IMMERKAER_MASK, mode = "nearest"
  )[ 1:-1, 1:-1 ]
  height, width = image_.shape
  noise_sigma : float = float(
    np.sqrt( np.pi / 2.0 ) * np.sum( np.abs( response ) )
    / ( 6.0 * ( width - 2 ) * ( height - 2 ) )
  )

  assert noise_sigma >= 0.0, "invalid noise sigma"

  return noise_sigma
# ==============================================================================
def estimate_background_mean( image_ ):
  """
  Background intensity of a graylevel image: the mean of the pixels at or
  below the Otsu threshold. A constant image returns its own value.

  Args:
    image_ (np.ndarray): 2D graylevel image

  Returns:
    float: background mean in raw intensity units
  """
  assert image_.ndim == 2, "image_ must be 2D"

  image_f64 : np.ndarray = image_.astype( np.float64 )
  if np.ptp( image_f64 ) == 0.0:
    return float( image_f64.flat[ 0 ] )

  threshold : float = float( threshold_otsu( image_ ) )
  background_pixels : np.ndarray = image_f64[ image_f64 <= threshold ]

  assert background_pixels.size > 0, "no background pixels below Otsu"

  return float( np.mean( background_pixels ) )
# ==============================================================================
def calculate_window_rose_snr_map(
    image_,
    window_mean_,
  ):
  """
  Rose signal-to-noise ratio of every window from its mean map:
  ( window_mean - background_mean ) / noise_sigma.

  Args:
    image_ (np.ndarray): 2D graylevel image the windows were cut from
    window_mean_ (np.ndarray): window mean map, raw intensity units

  Returns:
    ndarray[float32] with the shape of window_mean_. A zero noise sigma
    gives +inf where the window is above background and 0.0 elsewhere.
  """
  assert window_mean_.ndim == 2, "window_mean_ must be a 2D map"

  background_mean : float = estimate_background_mean( image_ )
  noise_sigma : float = estimate_noise_sigma( image_ )
  contrast : np.ndarray = window_mean_ - background_mean

  if noise_sigma == 0.0:
    rose_snr : np.ndarray = np.where( contrast > 0.0, np.inf, 0.0 )
  else:
    rose_snr = contrast / noise_sigma

  rose_snr = rose_snr.astype( np.float32 )

  assert rose_snr.shape == window_mean_.shape, "shape mismatch in Rose map"

  return rose_snr
# ==============================================================================
def calculate_window_moment_maps(
    image_,
    rows_,
    cols_,
    window_size_x_,
    window_size_y_,
  ):
  """
  Mean and mean of squares of every (row, col) window start in
  rows_ x cols_, in raw uint8 units, read from summed-area tables built
  once in O(H*W).

  The mean of squares is exact: both tables are int64 and the division is
  the only floating point operation.

  Returns:
    tuple[ndarray[float64], ndarray[float64]]: window mean and window mean
    of squares, both of shape (len(rows_), len(cols_))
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
  window_mean_square = _window_sums( sumsq_table ) / window_area

  return window_mean, window_mean_square
# ==============================================================================
def calculate_window_std_from_moments( window_mean_, window_mean_square_ ):
  """
  Population std, in raw uint8 units, from the maps returned by
  calculate_window_moment_maps.

  Returns:
    ndarray[float32] with the shape of the inputs
  """
  window_variance = np.maximum(
    window_mean_square_ - window_mean_ ** 2,
    0.0,
  )

  return np.sqrt( window_variance ).astype( np.float32 )
# ==============================================================================
def calculate_window_std_map(
    image_,
    rows_,
    cols_,
    window_size_x_,
    window_size_y_,
  ):
  """
  Population std of every (row, col) window start in rows_ x cols_, in raw
  uint8 units, read from summed-area tables built once in O(H*W).

  Shared by the noise prefilter and by the classic-contrast scoring, which
  is std/255, so both read the same map instead of recomputing the std per
  window in a Python loop.

  Returns:
    ndarray[float32] of shape (len(rows_), len(cols_))
  """
  window_mean, window_mean_square = calculate_window_moment_maps(
    image_, rows_, cols_, window_size_x_, window_size_y_
  )

  return calculate_window_std_from_moments( window_mean, window_mean_square )
# ==============================================================================
def window_rose_criteria(
    image_,
    rows_,
    cols_,
    window_size_x_,
    window_size_y_,
    rose_factor_ = DEFAULT_ROSE_FACTOR,
  ):
  """
  Vectorized Rose criterion prefilter for every (row, col) window start in
  rows_ x cols_.

  Returns:
    ndarray[bool] of shape (len(rows_), len(cols_)): True where
    ( window_mean - background_mean ) / noise_sigma >= rose_factor_.
  """
  assert rose_factor_ > 0.0, "rose_factor_ must be positive"

  window_mean, _ = calculate_window_moment_maps(
    image_, rows_, cols_, window_size_x_, window_size_y_
  )
  rose_snr : np.ndarray = calculate_window_rose_snr_map( image_, window_mean )

  return rose_snr >= rose_factor_
# ==============================================================================
