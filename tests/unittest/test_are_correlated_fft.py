
import numpy as np
from lib.auto_roi import are_correlated_fft
# ==============================================================================
def test_identical_windows_are_correlated( random_window_uint8 ):
  assert are_correlated_fft( random_window_uint8, random_window_uint8 ) is True
# ==============================================================================
def test_independent_noise_is_not_correlated():
  rng = np.random.default_rng( 0 )
  first = rng.integers( 0, 256, size = ( 64, 64 ), dtype = np.uint8 )
  second = rng.integers( 0, 256, size = ( 64, 64 ), dtype = np.uint8 )
  assert are_correlated_fft( first, second ) is False
