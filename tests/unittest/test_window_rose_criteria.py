import numpy as np
import pytest
from lib.auto_roi import (
  calculate_window_moment_maps,
  calculate_window_rose_snr_map,
  estimate_background_mean,
  estimate_noise_sigma,
  window_rose_criteria,
)
# ==============================================================================
def build_image( sigma_, signal_ = 120, background_ = 20, seed_ = 0 ):
  generator = np.random.default_rng( seed_ )
  image = np.full( ( 80, 80 ), background_, dtype = np.float64 )
  image[ 20:50, 30:60 ] = signal_
  image += generator.normal( 0.0, sigma_, image.shape )
  return np.clip( np.round( image ), 0, 255 ).astype( np.uint8 )
# ==============================================================================
@pytest.mark.parametrize( "sigma", [ 2.0, 5.0, 10.0 ] )
def test_noise_sigma_recovers_gaussian_noise( sigma ):
  generator = np.random.default_rng( 3 )
  image = np.clip(
    generator.normal( 128.0, sigma, ( 200, 200 ) ), 0, 255
  ).astype( np.uint8 )
  assert estimate_noise_sigma( image ) == pytest.approx( sigma, rel = 0.15 )
# ==============================================================================
def test_noise_sigma_of_flat_image_is_zero():
  image = np.full( ( 30, 30 ), 77, dtype = np.uint8 )
  assert estimate_noise_sigma( image ) == 0.0
# ==============================================================================
def test_background_mean_is_dark_region():
  image = build_image( 3.0 )
  assert estimate_background_mean( image ) == pytest.approx( 20.0, abs = 1.5 )
# ==============================================================================
def test_background_mean_of_flat_image_is_its_value():
  image = np.full( ( 30, 30 ), 77, dtype = np.uint8 )
  assert estimate_background_mean( image ) == 77.0
# ==============================================================================
def test_rose_snr_matches_definition():
  image = build_image( 4.0 )
  rows = np.arange( 0, 71, 10 )
  cols = np.arange( 0, 71, 10 )
  window_mean, _ = calculate_window_moment_maps( image, rows, cols, 10, 10 )
  rose_map = calculate_window_rose_snr_map( image, window_mean )
  expected = window_mean / estimate_noise_sigma( image )
  assert rose_map.shape == ( len( rows ), len( cols ) )
  assert np.allclose( rose_map, expected, rtol = 1e-5 )
# ==============================================================================
def test_rose_criteria_keeps_signal_rejects_background():
  image = build_image( 4.0 )
  rows = np.arange( 0, 71, 10 )
  cols = np.arange( 0, 71, 10 )
  mask = window_rose_criteria( image, rows, cols, 10, 10 )
  assert mask[ 3, 4 ]
  assert not mask[ 0, 0 ]
  assert not mask[ 6, 0 ]
# ==============================================================================
def test_rose_criteria_rejects_low_snr_noise():
  generator = np.random.default_rng( 5 )
  image = np.clip(
    generator.normal( 20.0, 10.0, ( 80, 80 ) ), 0, 255
  ).astype( np.uint8 )
  rows = np.arange( 0, 71, 10 )
  mask = window_rose_criteria( image, rows, rows, 10, 10 )
  assert not np.any( mask )
# ==============================================================================
def test_rose_criteria_passes_bright_flat_background():
  generator = np.random.default_rng( 5 )
  image = np.clip(
    generator.normal( 100.0, 4.0, ( 80, 80 ) ), 0, 255
  ).astype( np.uint8 )
  rows = np.arange( 0, 71, 10 )
  mask = window_rose_criteria( image, rows, rows, 10, 10 )
  assert np.all( mask )
# ==============================================================================
def test_rose_factor_is_monotonic():
  image = build_image( 8.0 )
  rows = np.arange( 0, 71, 5 )
  loose = window_rose_criteria( image, rows, rows, 10, 10, 2.0 )
  strict = window_rose_criteria( image, rows, rows, 10, 10, 8.0 )
  assert np.sum( strict ) <= np.sum( loose )
# ==============================================================================
def test_rose_factor_must_be_positive():
  image = build_image( 4.0 )
  rows = np.arange( 0, 71, 10 )
  with pytest.raises( AssertionError ):
    window_rose_criteria( image, rows, rows, 10, 10, 0.0 )
