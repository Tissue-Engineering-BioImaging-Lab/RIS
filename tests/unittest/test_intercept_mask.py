import numpy as np
import pytest
from lib.auto_roi import intercept, intercept_mask
# ==============================================================================
def test_mask_matches_scalar_intercept_elementwise():
  generator = np.random.default_rng( 0 )
  rows = generator.integers( 0, 200, size = 500 )
  cols = generator.integers( 0, 200, size = 500 )
  anchor = ( 100, 100 )
  mask = intercept_mask( anchor, rows, cols, 30 )
  expected = [
    intercept( anchor, ( int( r ), int( c ) ), 30 )
    for r, c in zip( rows, cols )
  ]
  assert mask.dtype == bool
  assert mask.tolist() == expected
# ==============================================================================
@pytest.mark.parametrize( "roi_size", [ 1, 10, 60, 800 ] )
def test_mask_boundary_follows_sqrt2_threshold( roi_size ):
  limit = roi_size * np.sqrt( 2 )
  just_inside = int( np.floor( limit - 1e-6 ) )
  just_outside = int( np.ceil( limit + 1e-6 ) )
  rows = np.array( [ just_inside, just_outside ] )
  cols = np.zeros( 2, dtype = rows.dtype )
  assert intercept_mask( ( 0, 0 ), rows, cols, roi_size ).tolist() == [
    True,
    False,
  ]
# ==============================================================================
def test_empty_candidates_return_empty_mask():
  empty = np.array( [], dtype = np.int64 )
  assert intercept_mask( ( 0, 0 ), empty, empty, 10 ).shape == ( 0, )
# ==============================================================================
def test_shape_mismatch_raises_assertion():
  with pytest.raises( AssertionError ):
    intercept_mask( ( 0, 0 ), np.zeros( 3 ), np.zeros( 4 ), 10 )
