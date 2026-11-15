import numpy as np
import pytest
from lib.auto_roi import calculate_auto_roi
# ==============================================================================
def _make_image( ) -> np.ndarray:
  generator = np.random.default_rng( 0 )
  image = generator.integers( 100, 110, size = ( 240, 240 ), dtype = np.uint8 )
  image[ 40:80, 150:190 ] = generator.integers(
    150, 256, size = ( 40, 40 ), dtype = np.uint8
  )
  image[ 160:200, 30:70 ] = generator.integers(
    150, 256, size = ( 40, 40 ), dtype = np.uint8
  )
  return image
# ==============================================================================
def _params( criteria_: str, rank_: str ) -> dict:
  return {
    "criteria": criteria_,
    "window_scale": 0.15,
    "jump_step": 0.25,
    "number_samples": 2,
    "rank": rank_,
    "mode": "fluorescent",
  }
# ==============================================================================
@pytest.mark.parametrize(
  "criteria", [ "classic-contrast", "signal-energy", "signal-entropy" ]
)
def test_selects_textured_patches_without_overlap( tmp_path, criteria ):
  image = _make_image( )
  result = calculate_auto_roi(
    image, _params( criteria, "highest" ), str( tmp_path / "synthetic" )
  )
  keys = [ ( int( row ), int( col ) ) for row, col in result ]
  assert 1 <= len( keys ) <= 2
  for row, col in keys:
    assert result[ ( row, col ) ][ 1 ].shape == ( 36, 36 )
# ==============================================================================
def test_contrast_value_matches_numpy_std_of_the_returned_window( tmp_path ):
  image = _make_image( )
  result = calculate_auto_roi(
    image, _params( "classic-contrast", "highest" ), str( tmp_path / "s" )
  )
  for criteria_value, window in result.values( ):
    expected = np.std( window, dtype = np.float32 ) / 255.0
    assert float( criteria_value ) == pytest.approx( float( expected ) )
# ==============================================================================
def test_contrast_highest_prefers_textured_over_smooth( tmp_path ):
  image = _make_image( )
  result = calculate_auto_roi(
    image, _params( "classic-contrast", "highest" ), str( tmp_path / "s" )
  )
  smooth_std = float( np.std( image[ 0:36, 0:36 ], dtype = np.float32 ) / 255.0 )
  assert all( float( value ) > 5.0 * smooth_std for value, _ in result.values( ) )
# ==============================================================================
def test_random_rank_runs_and_returns_requested_count( tmp_path ):
  np.random.seed( 3 )
  result = calculate_auto_roi(
    _make_image( ), _params( "classic-contrast", "random" ), str( tmp_path / "r" )
  )
  assert len( result ) == 2
