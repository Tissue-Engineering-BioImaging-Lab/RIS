import numpy as np
import pytest
from lib.auto_roi import (
  calculate_image_energy,
  calculate_image_entropy,
  calculate_window_entropy_map,
  calculate_window_moment_maps,
  calculate_window_std_from_moments,
  calculate_window_std_map,
)

UINT8_MAX : float = 255.0
# ==============================================================================
def build_grid( shape_ : tuple, side_ : int, step_ : int ) -> tuple:
  rows : np.ndarray = np.arange( 0, shape_[ 0 ] - side_ + 1, step_ )
  cols : np.ndarray = np.arange( 0, shape_[ 1 ] - side_ + 1, step_ )

  return rows, cols
# ==============================================================================
@pytest.mark.parametrize( "side, step", [ ( 3, 1 ), ( 8, 3 ), ( 15, 4 ), ( 20, 25 ) ] )
def test_entropy_map_matches_reference_per_window( side, step ):
  generator = np.random.default_rng( 0 )
  image = generator.integers( 0, 256, size = ( 60, 70 ), dtype = np.uint8 )
  rows, cols = build_grid( image.shape, side, step )
  entropy_map = calculate_window_entropy_map( image, rows, cols, side, side )
  assert entropy_map.shape == ( len( rows ), len( cols ) )
  for i, row in enumerate( rows ):
    for j, col in enumerate( cols ):
      expected = calculate_image_entropy(
        image[ row : row + side, col : col + side ]
      )
      assert entropy_map[ i, j ] == pytest.approx( expected, abs = 1e-12 )
# ==============================================================================
def test_entropy_map_low_cardinality_image():
  generator = np.random.default_rng( 3 )
  image = generator.choice( [ 0, 17, 255 ], size = ( 40, 50 ) ).astype( np.uint8 )
  rows, cols = build_grid( image.shape, 9, 2 )
  entropy_map = calculate_window_entropy_map( image, rows, cols, 9, 9 )
  assert np.all( entropy_map <= np.log2( 3.0 ) + 1e-12 )
  assert entropy_map[ 3, 4 ] == pytest.approx(
    calculate_image_entropy( image[ 6 : 15, 8 : 17 ] ), abs = 1e-12
  )
# ==============================================================================
def test_entropy_map_flat_image_is_zero():
  image = np.full( ( 30, 30 ), 200, dtype = np.uint8 )
  rows, cols = build_grid( image.shape, 10, 5 )
  assert np.all( calculate_window_entropy_map( image, rows, cols, 10, 10 ) == 0.0 )
# ==============================================================================
def test_entropy_map_window_equal_to_image():
  generator = np.random.default_rng( 4 )
  image = generator.integers( 0, 256, size = ( 12, 12 ), dtype = np.uint8 )
  entropy_map = calculate_window_entropy_map(
    image, np.array( [ 0 ] ), np.array( [ 0 ] ), 12, 12
  )
  assert entropy_map[ 0, 0 ] == pytest.approx(
    calculate_image_entropy( image ), abs = 1e-12
  )
# ==============================================================================
def test_entropy_map_band_mask_skips_unrequested_bands():
  generator = np.random.default_rng( 5 )
  image = generator.integers( 0, 256, size = ( 60, 60 ), dtype = np.uint8 )
  rows, cols = build_grid( image.shape, 10, 5 )
  full_map = calculate_window_entropy_map( image, rows, cols, 10, 10 )
  band_mask = np.zeros( full_map.shape, dtype = bool )
  band_mask[ 2 ] = True
  band_mask[ 7, 3 ] = True
  masked_map = calculate_window_entropy_map(
    image, rows, cols, 10, 10, band_mask
  )
  assert np.array_equal( masked_map[ band_mask ], full_map[ band_mask ] )
  assert np.all( masked_map[ 0 ] == 0.0 )
  assert np.all( masked_map[ 3 ] == 0.0 )
  assert np.array_equal( masked_map[ 7 ], full_map[ 7 ] )
# ==============================================================================
def test_entropy_map_rejects_invalid_inputs():
  image = np.zeros( ( 20, 20 ), dtype = np.uint8 )
  rows = np.arange( 0, 11, 5 )
  with pytest.raises( AssertionError ):
    calculate_window_entropy_map( image.astype( np.float32 ), rows, rows, 10, 10 )
  with pytest.raises( AssertionError ):
    calculate_window_entropy_map( image, rows, rows, 11, 10 )
  with pytest.raises( AssertionError ):
    calculate_window_entropy_map( image, rows[ ::-1 ], rows, 10, 10 )
  with pytest.raises( AssertionError ):
    calculate_window_entropy_map( image, np.array( [], dtype = int ), rows, 10, 10 )
  with pytest.raises( AssertionError ):
    calculate_window_entropy_map(
      image, rows, rows, 10, 10, np.ones( ( 1, 1 ), dtype = bool )
    )
# ==============================================================================
@pytest.mark.parametrize( "side, step", [ ( 3, 1 ), ( 8, 3 ), ( 15, 4 ) ] )
def test_energy_from_moments_matches_reference_per_window( side, step ):
  generator = np.random.default_rng( 1 )
  image = generator.integers( 0, 256, size = ( 60, 70 ), dtype = np.uint8 )
  rows, cols = build_grid( image.shape, side, step )
  _, mean_square = calculate_window_moment_maps( image, rows, cols, side, side )
  energy_map = mean_square / ( UINT8_MAX ** 2 )
  for i, row in enumerate( rows ):
    for j, col in enumerate( cols ):
      expected = calculate_image_energy(
        image[ row : row + side, col : col + side ]
      )
      assert energy_map[ i, j ] == pytest.approx( expected, rel = 1e-5 )
# ==============================================================================
def test_energy_extremes():
  zeros = np.zeros( ( 20, 20 ), dtype = np.uint8 )
  maxima = np.full( ( 20, 20 ), 255, dtype = np.uint8 )
  rows = np.arange( 0, 11, 5 )
  assert np.all( calculate_window_moment_maps( zeros, rows, rows, 10, 10 )[ 1 ] == 0.0 )
  assert np.allclose(
    calculate_window_moment_maps( maxima, rows, rows, 10, 10 )[ 1 ] / UINT8_MAX ** 2,
    1.0,
  )
# ==============================================================================
def test_std_map_is_derived_from_the_moment_maps():
  generator = np.random.default_rng( 2 )
  image = generator.integers( 0, 256, size = ( 40, 40 ), dtype = np.uint8 )
  rows, cols = build_grid( image.shape, 10, 5 )
  mean, mean_square = calculate_window_moment_maps( image, rows, cols, 10, 10 )
  assert np.array_equal(
    calculate_window_std_from_moments( mean, mean_square ),
    calculate_window_std_map( image, rows, cols, 10, 10 ),
  )
# ==============================================================================
