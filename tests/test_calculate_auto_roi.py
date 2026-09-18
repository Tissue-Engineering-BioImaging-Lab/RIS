
import numpy as np
import pytest
from lib.auto_roi import calculate_auto_roi
# ==============================================================================
def test_full_pipeline_produces_expected_artifacts( tmp_path, sample_image_uint8 ):
  # Crop down to keep the windowing sweep fast; the real 2501x2501 fixture
  # would take tens of seconds per run.
  small_image = sample_image_uint8[ 0:300, 0:300 ]

  params = {
    "criteria": "classic-contrast",
    "window_scale": 0.25,
    "jump_step": 0.2,
    "number_samples": 2,
    "rank": "highest",
    "mode": "fluorescent",
  }

  output_filename = tmp_path / "sample_image"
  result = calculate_auto_roi( small_image, params, str( output_filename ) )

  assert len( result ) > 0

  assert ( tmp_path / "csv" ).is_dir()
  assert len( list( ( tmp_path / "csv" ).glob( "*.csv" ) ) ) == 1

  assert ( tmp_path / "rois" ).is_dir()
  assert len( list( ( tmp_path / "rois" ).glob( "*.tif" ) ) ) == len( result )

  assert len( list( tmp_path.glob( "*.png" ) ) ) == 1
  assert len( list( tmp_path.glob( "*.pdf" ) ) ) == 1
  assert len( list( tmp_path.glob( "*.json" ) ) ) == 1
# ==============================================================================
def test_rejects_non_uint8_image( tmp_path ):
  float_image = np.zeros( ( 32, 32 ), dtype = np.float32 )
  params = { "criteria": "classic-contrast", "window_scale": 0.25 }

  with pytest.raises( AssertionError ):
    calculate_auto_roi( float_image, params, str( tmp_path / "out" ) )
