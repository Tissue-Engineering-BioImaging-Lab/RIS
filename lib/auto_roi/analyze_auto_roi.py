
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
  
  criteria_list = []

  for position, criteria_value in optimal_windows_.items():
    criteria_list.append( criteria_value[ 0 ] )

  criteria_mean = mean( criteria_list )
  criteria_median = median( criteria_list )
  criteria_std = std( criteria_list )

  results = {
    'Criteria': [ criteria_metric_ ],
    'Mean': [ criteria_mean ],
    'Median': [ criteria_median ],
    'SD': [ criteria_std ],
    'Window Scale': [ window_scale_ ]
  }

  results_df = DataFrame( results )
  
  label_window_scale = f"{window_scale_:.2f}".replace( ".", "-" )
  
  results_df.to_csv(
    os.path.join(
      f"{output_filename_}_criteria-{criteria_metric_}_window-scale-{label_window_scale}.csv",
    ),
    index=False
  )