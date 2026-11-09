
import numpy as np
from lib.auto_roi import calculate_glcm_energy
# ==============================================================================
def test_max_energy_for_constant_window( zero_window_uint8 ):
  assert np.isclose( calculate_glcm_energy( zero_window_uint8 ), 1.0 )
# ==============================================================================
def test_lower_energy_for_varying_window( random_window_uint8 ):
  energy = calculate_glcm_energy( random_window_uint8 )
  assert 0.0 <= energy < 1.0
