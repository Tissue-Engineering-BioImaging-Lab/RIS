
import numpy as np
from lib.auto_roi import calculate_image_snr
# ==============================================================================
def test_zero_when_std_zero( zero_window_uint8 ):
  assert calculate_image_snr( zero_window_uint8 ) == 0.0
# ==============================================================================
def test_matches_manual_formula( random_window_uint8 ):
  mean = np.mean( random_window_uint8 )
  std = np.std( random_window_uint8 )
  expected = float( mean**2 / std**2 )
  assert np.isclose( calculate_image_snr( random_window_uint8 ), expected )
# ==============================================================================
def test_non_negative_for_real_window( sample_window_uint8 ):
  assert calculate_image_snr( sample_window_uint8 ) >= 0.0
