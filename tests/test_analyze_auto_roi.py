
import numpy as np
import pandas as pd
from lib.auto_roi import analyze_auto_roi
# ==============================================================================
def test_writes_expected_csv_columns_and_rows( tmp_path ):
  window = np.zeros( ( 4, 4 ), dtype = np.uint8 )
  optimal_windows = {
    ( 0, 0 ): [ 1.5, window ],
    ( 10, 20 ): [ 2.5, window ],
  }

  output_filename = tmp_path / "results"
  analyze_auto_roi( optimal_windows, "classic-contrast", 0.25, str( output_filename ) )

  csv_files = list( tmp_path.glob( "*.csv" ) )
  assert len( csv_files ) == 1

  data_frame = pd.read_csv( csv_files[0] )
  assert list( data_frame.columns ) == [
    "position_x", "position_y", "criteria", "criteria_value", "window_scale",
  ]
  assert len( data_frame ) == 2
  assert set( data_frame[ "criteria_value" ] ) == { 1.5, 2.5 }
