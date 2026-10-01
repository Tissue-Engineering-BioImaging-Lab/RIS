
import numpy as np
from lib.auto_roi import calculate_glcm_entropy
# ==============================================================================
def test_zero_for_constant_window( zero_window_uint8 ):
  assert np.isclose( calculate_glcm_entropy( zero_window_uint8 ), 0.0 )
# ==============================================================================
def test_positive_for_varying_window( random_window_uint8 ):
  assert calculate_glcm_entropy( random_window_uint8 ) > 0.0
