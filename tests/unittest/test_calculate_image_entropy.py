
import numpy as np
from lib.auto_roi import calculate_image_entropy
# ==============================================================================
def test_zero_for_constant_window( zero_window_uint8 ):
  assert np.isclose( calculate_image_entropy( zero_window_uint8 ), 0.0 )
# ==============================================================================
def test_positive_for_varying_window( random_window_uint8 ):
  assert calculate_image_entropy( random_window_uint8 ) > 0.0
# ==============================================================================
def test_finite_for_real_window( sample_window_uint8 ):
  assert np.isfinite( calculate_image_entropy( sample_window_uint8 ) )
