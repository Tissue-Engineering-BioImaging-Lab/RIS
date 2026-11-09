
import os as os

from pandas import (
  DataFrame
)
from lib.log import Logger

# ==============================================================================
def analyze_auto_roi(
    optimal_windows_,
    criteria_metric_,
    window_scale_,
    output_filename_,
    file_tag_ = ""
  ):
  
  log = Logger.get_logger( )
  log.info(f"Entering {os.path.basename(__file__)}")

  rois_data_list = []
  
  for position, criteria_value in optimal_windows_.items():

    rois_data_list.append(
      {
        'position_x': int(position[1]),
        'position_y': int(position[0]),
        'criteria': criteria_metric_,
        'criteria_value': float(criteria_value[0]),
        'window_scale': window_scale_,
      }
    )
  
  results_df = DataFrame(
    rois_data_list,
  )
  
  label_window_scale = f"{window_scale_:.2f}".replace( ".", "-" )
  file_suffix = f"_{file_tag_}" if file_tag_ else ""
  
  results_df.to_csv(
    os.path.join(
      f"{output_filename_}_criteria-{criteria_metric_}_window-scale-{label_window_scale}{file_suffix}.csv",
    ),
    index=False
  )