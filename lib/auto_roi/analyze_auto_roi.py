
import numpy as np
import pandas as pd
# ==============================================================================
def analyze_auto_roi(
  optimal_windows_,
  criteria_metric_,
  window_scale_,
  results_folder_,
  clean_file_name_
 ):

  criteria_list = []

  for position, criteria_value in optimal_windows_.items():
    criteria_list.append( criteria_value[ 0 ] )

  criteria_mean = np.mean( criteria_list )
  criteria_median = np.median( criteria_list )
  criteria_std = np.std( criteria_list )

  results = {
    'Criteria': [ criteria_metric_ ],
    'Mean': [ criteria_mean ],
    'Median': [ criteria_median ],
    'SD': [ criteria_std ],
    'Window Scale': [ window_scale_ ]
  }

  results_df = pd.DataFrame( results )

  results_df.to_csv(
    f"{results_folder_}/{clean_file_name_}_{criteria_metric_}_{window_scale_:.2f}.csv",
    index=False
  )