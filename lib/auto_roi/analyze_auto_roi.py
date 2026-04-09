
import os as os
from numpy import (
  mean,
  median,
  std
)
from pandas import (
  DataFrame
)
from lib.log import Logger
# ==============================================================================
def analyze_auto_roi(
    optimal_windows_,
    criteria_metric_,
    window_scale_,
    output_filename_
  ):
  
  log = Logger.get_logger( )
  log.info(f"Entering {os.path.basename(__file__)}")
  
  col_names = ['Position','Criteria','Mean','Window Scale' ]
  
  rois_data_list = []
  
  for position, criteria_value in optimal_windows_.items():

    rois_data_list.append(
      {
        'position': position,
        'criteria': criteria_metric_,
        'criteria_value': criteria_value,
        'window_scale': window_scale_,
      }
    )
  
  results_df = DataFrame(
    rois_data_list,
  )
  
  label_window_scale = f"{window_scale_:.2f}".replace( ".", "-" )
  
  results_df.to_csv(
    os.path.join(
      f"{output_filename_}_criteria-{criteria_metric_}_window-scale-{label_window_scale}.csv",
    ),
    index=False
  )