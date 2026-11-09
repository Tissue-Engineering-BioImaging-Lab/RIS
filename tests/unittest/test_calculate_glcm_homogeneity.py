
import numpy as np
from lib.auto_roi import calculate_glcm_homogeneity
# ==============================================================================
def test_max_homogeneity_for_constant_window( zero_window_uint8 ):
  assert np.isclose( calculate_glcm_homogeneity( zero_window_uint8 ), 1.0 )
# ==============================================================================
def test_lower_homogeneity_for_varying_window( random_window_uint8 ):
  homogeneity = calculate_glcm_homogeneity( random_window_uint8 )
  assert 0.0 <= homogeneity < 1.0
