
import numpy as np
from lib.auto_roi import calculate_image_energy
# ==============================================================================
def test_zero_for_black_window( zero_window_uint8 ):
  assert calculate_image_energy( zero_window_uint8 ) == 0.0
# ==============================================================================
def test_one_for_white_window( max_window_uint8 ):
  assert np.isclose( calculate_image_energy( max_window_uint8 ), 1.0 )
# ==============================================================================
def test_bounded_for_real_window( sample_window_uint8 ):
  energy = calculate_image_energy( sample_window_uint8 )
  assert np.isfinite( energy )
  assert 0.0 <= energy <= 1.0
