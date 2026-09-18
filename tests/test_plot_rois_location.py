
from lib.auto_roi import plot_rois_location
# ==============================================================================
def test_writes_non_empty_png( tmp_path, sample_window_uint8 ):
  optimal_windows = {
    ( 0, 0 ): [ 1.5, sample_window_uint8 ],
    ( 32, 32 ): [ 2.5, sample_window_uint8 ],
  }

  output_filename = tmp_path / "plot"
  plot_rois_location(
    image_ = sample_window_uint8,
    optimal_windows_ = optimal_windows,
    window_size_x_ = 16,
    criteria_metric_ = "classic-contrast",
    output_filename_ = str( output_filename ),
    window_scale_ = 0.25,
  )

  png_files = list( tmp_path.glob( "*.png" ) )
  assert len( png_files ) == 1
  assert png_files[0].stat().st_size > 0
