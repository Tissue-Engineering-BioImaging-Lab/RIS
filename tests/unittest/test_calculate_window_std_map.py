import numpy as np
import pytest
from lib.auto_roi import calculate_window_std_map
# ==============================================================================
@pytest.mark.parametrize( "side", [ 3, 8, 15 ] )
def test_map_matches_numpy_std_per_window( side ):
  generator = np.random.default_rng( 0 )
  image = generator.integers( 0, 256, size = ( 60, 70 ), dtype = np.uint8 )
  rows = np.arange( 0, 60 - side + 1, 3 )
  cols = np.arange( 0, 70 - side + 1, 4 )
  std_map = calculate_window_std_map( image, rows, cols, side, side )
  assert std_map.shape == ( len( rows ), len( cols ) )
  for i, row in enumerate( rows ):
    for j, col in enumerate( cols ):
      expected = np.std( image[ row : row + side, col : col + side ], dtype = np.float64 )
      assert std_map[ i, j ] == pytest.approx( expected, rel = 1e-5, abs = 1e-4 )
# ==============================================================================
def test_flat_image_has_zero_std():
  image = np.full( ( 30, 30 ), 200, dtype = np.uint8 )
  rows = np.arange( 0, 21, 5 )
  std_map = calculate_window_std_map( image, rows, rows, 10, 10 )
  assert np.all( std_map == 0.0 )
