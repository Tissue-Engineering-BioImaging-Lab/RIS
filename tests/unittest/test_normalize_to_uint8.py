
import numpy as np
from lib.image_process import normalize_to_uint8
# ==============================================================================
def test_output_dtype_and_range():
  image = np.linspace( 0, 1000, 100 ).reshape( 10, 10 ).astype( np.float32 )
  result = normalize_to_uint8( image )

  assert result.dtype == np.uint8
  assert result.min() >= 0
  assert result.max() <= 254
# ==============================================================================
def test_constant_image_does_not_divide_by_zero():
  image = np.full( ( 10, 10 ), 42.0, dtype = np.float32 )
  result = normalize_to_uint8( image )

  assert result.dtype == np.uint8
  assert np.all( np.isfinite( result ) )
# ==============================================================================
def test_percentile_clipping_ignores_outliers():
  # A single extreme outlier among 2500 pixels falls above the 99th
  # percentile, so the bulk signal should saturate near the top of the
  # output range instead of being compressed near zero by the outlier.
  image = np.full( ( 50, 50 ), 100.0, dtype = np.float32 )
  image[ 0, 0 ] = 1e6

  result = normalize_to_uint8( image, low_pct = 0, high_pct = 99 )

  assert result[ 25, 25 ] > 200
