
from lib.auto_roi import calculate_glcm_contrast
# ==============================================================================
def test_zero_for_constant_window( zero_window_uint8 ):
  assert calculate_glcm_contrast( zero_window_uint8 ) == 0.0
# ==============================================================================
def test_positive_for_varying_window( random_window_uint8 ):
  assert calculate_glcm_contrast( random_window_uint8 ) > 0.0
