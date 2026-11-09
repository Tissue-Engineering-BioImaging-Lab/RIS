
from lib.auto_roi import auto_roi
# ==============================================================================
def test_auto_roi_processes_real_file_end_to_end( tmp_path, sample_tif_paths ):
  params = {
    "criteria": "classic-contrast",
    "window_scale": 0.2,
    "jump_step": 0.2,
    "number_samples": 1,
    "rank": "highest",
    "mode": "fluorescent",
  }

  result = auto_roi( sample_tif_paths[0], params, str( tmp_path ) )

  assert result is not None
  assert len( result ) > 0
# ==============================================================================
def test_auto_roi_returns_none_on_missing_file( tmp_path ):
  params = { "criteria": "classic-contrast", "window_scale": 0.2 }
  result = auto_roi( str( tmp_path / "missing.tif" ), params, str( tmp_path ) )
  assert result is None
