
import numpy as np
from lib.auto_roi import calculate_contrast_classic
# ==============================================================================
def test_zero_for_constant_window( zero_window_uint8 ):
  assert calculate_contrast_classic( zero_window_uint8 ) == 0.0
# ==============================================================================
def test_positive_for_varying_window( random_window_uint8 ):
  assert calculate_contrast_classic( random_window_uint8 ) > 0.0
# ==============================================================================
def test_matches_manual_std( sample_window_uint8 ):
  expected = np.std(
    sample_window_uint8.astype( np.float32 ) / 255.0,
    ddof = 0,
    dtype = np.float32,
  )
  actual = calculate_contrast_classic( sample_window_uint8 )
  assert np.isclose( actual, expected )
