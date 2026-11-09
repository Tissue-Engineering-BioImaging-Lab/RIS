
import numpy as np
from lib.auto_roi import is_window_above_noise_floor
# ==============================================================================
def test_flat_window_is_below_noise_floor( zero_window_uint8 ):
  assert bool( is_window_above_noise_floor( zero_window_uint8 ) ) is False
# ==============================================================================
def test_saturated_window_is_below_noise_floor( max_window_uint8 ):
  assert bool( is_window_above_noise_floor( max_window_uint8 ) ) is False
# ==============================================================================
def test_random_window_is_above_noise_floor( random_window_uint8 ):
  assert bool( is_window_above_noise_floor( random_window_uint8 ) ) is True
# ==============================================================================
def test_matches_manual_std_on_a_real_fixture_crop( sample_window_uint8 ):
  # Content-agnostic by design: the real fixture's top-left crop happens to
  # be flat stitching padding (std 0.0) on the current tests/images/ set, so
  # this doesn't assert a pass/fail truth value tied to that content - it
  # only confirms the function's std computation matches a direct
  # recomputation, the same pattern test_calculate_contrast_classic.py uses.
  expected_std = np.std( sample_window_uint8, ddof = 0, dtype = np.float32 )
  assert bool( is_window_above_noise_floor( sample_window_uint8 ) ) == bool( expected_std >= 0.2 )
