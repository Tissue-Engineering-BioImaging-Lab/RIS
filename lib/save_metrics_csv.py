import os as os
import pandas as pd

# ==============================================================================
def save_metrics_csv( metrics_, image_file_ ):

  file_name = image_file_.split( "/" )[-1].split( "." )[0]
  results_path_dir = "../results/" + "/".join( image_file_.split( "/" )[2:-1] )+"/"

  output_folder = os.path.join( results_path_dir )

  os.makedirs( output_folder, exist_ok=True)

  metrics_df = pd.DataFrame( metrics_ )

  metrics_df.index.name = "Cell"
  metrics_df.reset_index( inplace = True )

  metrics_path_csv = os.path.join(
    os.path.dirname( output_folder ),
    f"{file_name}.csv"
  )

  metrics_df.to_csv( metrics_path_csv, index=False)

