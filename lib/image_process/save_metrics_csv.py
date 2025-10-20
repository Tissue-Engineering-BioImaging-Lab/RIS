from os import (
  makedirs,
)
from os.path import (
  join,
  dirname
)

from lib.log import (
  Logger
)
from pandas import (
  DataFrame
)

# ==============================================================================
def save_metrics_csv( metrics_, image_file_ ):
  '''
  Save the ROI's metrics to a csv file

  Parameters
  ----------
  metrics_ : _type_
    _description_
  image_file_ : _type_
    _description_
  '''
  log = Logger.get_logger()
  
  file_name = image_file_.split( "/" )[-1].split( "." )[0]
  results_path_dir = "../results/" + "/".join( image_file_.split( "/" )[2:-1] )+"/"
  log.debug( f"Saving {image_file_} with filename : {file_name}  to {results_path_dir}" )
  
  output_folder = join( results_path_dir )

  makedirs( output_folder, exist_ok=True)
  log.debug( f"output folder{output_folder} created " )
  metrics_df = DataFrame( metrics_ )

  metrics_df.index.name = "Cell"
  metrics_df.reset_index( inplace = True )

  metrics_path_csv = join(
    dirname( output_folder ),
    f"{file_name}.csv"
  )

  metrics_df.to_csv( metrics_path_csv, index=False)

