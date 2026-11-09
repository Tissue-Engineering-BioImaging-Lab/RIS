
from lib.processing import process_images_parallel
# ==============================================================================
def test_processes_real_fixtures_and_reports_progress( tmp_path, sample_tif_paths ):
  params = {
    "criteria": "classic-contrast",
    "window_scale": 0.2,
    "jump_step": 0.2,
    "number_samples": 1,
    "rank": "highest",
    "imaging_mode": "Fluorescent",
  }

  progress_events = []

  def on_progress( completed_count_, image_file_, status_, error_msg_ ):
    progress_events.append( ( completed_count_, image_file_, status_ ) )

  result = process_images_parallel(
    sample_tif_paths,
    params,
    str( tmp_path ),
    progress_callback_ = on_progress,
  )

  assert result[ "processed" ] == len( sample_tif_paths )
  assert result[ "errors" ] == []
  assert result[ "aborted" ] is False
  assert len( progress_events ) == len( sample_tif_paths )
  assert all( status == "success" for _, _, status in progress_events )
# ==============================================================================
def test_should_abort_stops_early( tmp_path, sample_tif_paths ):
  result = process_images_parallel(
    sample_tif_paths,
    { "criteria": "classic-contrast", "window_scale": 0.2 },
    str( tmp_path ),
    should_abort_ = lambda: True,
  )

  assert result[ "aborted" ] is True
  assert result[ "processed" ] == 0
