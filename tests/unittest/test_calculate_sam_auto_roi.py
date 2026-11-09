
import pytest
from pathlib import Path
from lib.image_process import load_any_image
from lib.ai_mode import calculate_sam_auto_roi
# ==============================================================================
pytestmark = pytest.mark.slow
# ==============================================================================
TESTS_DIR = Path( __file__ ).resolve().parent
# Snap-269-Airyscan-0001.tif's center crop has real, non-flat fluorescence
# content (std ~2.9 on a 0-255 scale) - unlike tests/conftest.py's generic
# sample_image_uint8 fixture, whose underlying file is now a large stitched
# composite (Experiment-524) with huge flat black stitching-padding regions
# near its corners/center, which would make a small crop of it an unreliable
# source of real candidate windows for a segmentation+noise-floor pipeline.
# ==============================================================================
@pytest.fixture( scope = "module" )
def content_rich_crop():
  image = load_any_image( str( TESTS_DIR / "images" / "Snap-269-Airyscan-0001.tif" ) )
  return image[ 1000:1500, 1000:1500 ]
# ==============================================================================
def test_full_pipeline_produces_expected_artifacts( tmp_path, content_rich_crop ):
  # device="cpu" avoids risking a CUDA OOM on this machine's 2 GB GPU.
  params = {
    "criteria": "classic-contrast",
    "window_scale": 0.25,
    "number_samples": 3,
    "rank": "highest",
    "mode": "fluorescent",
    "device": "cpu",
  }

  output_filename = tmp_path / "sample_image"
  result = calculate_sam_auto_roi( content_rich_crop, params, str( output_filename ) )

  # The ROI-count guarantee: AI-mode must return exactly what was asked for,
  # topping up from the grid fallback (and relaxing a segmentation pick if
  # its exclusion zone is what's blocking the top-up) if segmentation alone
  # falls short.
  assert len( result ) == params[ "number_samples" ]

  assert ( tmp_path / "csv" ).is_dir()
  assert len( list( ( tmp_path / "csv" ).glob( "*.csv" ) ) ) == 1

  assert ( tmp_path / "rois" ).is_dir()
  assert len( list( ( tmp_path / "rois" ).glob( "*.tif" ) ) ) == len( result )

  assert len( list( tmp_path.glob( "*.png" ) ) ) == 1
  assert len( list( tmp_path.glob( "*.pdf" ) ) ) == 1
  assert len( list( tmp_path.glob( "*.json" ) ) ) == 1
# ==============================================================================
def test_grid_fallback_tops_up_when_segmentation_falls_short( tmp_path, content_rich_crop ):
  # A deliberately high number_samples forces the grid fallback (and
  # likely the relaxation loop) to contribute ROIs beyond whatever
  # segmentation alone finds - the exact scenario the top-up logic exists
  # for.
  params = {
    "criteria": "classic-contrast",
    "window_scale": 0.15,
    "number_samples": 8,
    "rank": "highest",
    "mode": "fluorescent",
    "device": "cpu",
  }

  output_filename = tmp_path / "sample_image"
  result = calculate_sam_auto_roi( content_rich_crop, params, str( output_filename ) )

  assert len( result ) == params[ "number_samples" ]
