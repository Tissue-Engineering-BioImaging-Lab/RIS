import os as os
import pandas as pd
import lib as lib
# ==============================================================================
RESULTS_FOLDER = "./results/stats"
# ==============================================================================
def read_dataset( path_to_dir_, dataset_name_ ):

  log = lib.logger.LoggerFactory.get_logger()
  
  dataset_raw = pd.DataFrame({})

  assert os.makedirs( RESULTS_FOLDER, exist_ok=True ) is None, log.debug( f"Unable to create {RESULTS_FOLDER} folder." )

  for file in os.listdir( path_to_dir_ ):

    if file.endswith(".csv"):

      assert os.path.getsize( os.path.join( path_to_dir_, file ) ) > 0, log.debug( f"File {file} empty" )

      dataset = pd.read_csv( os.path.join( path_to_dir_, file ) )

      dataset["label"] = file.split( "." )[0]

      dataset_raw = pd.concat( [dataset_raw, dataset] )

  #  == Clean
  dataset_raw.sort_values( by='Criteria', ascending=False )
  dataset_raw.reset_index( drop = True, inplace = True )
  initial_size = dataset_raw.shape[0]

  nan_entries = dataset_raw.isna()
  null_entries = dataset_raw.isnull()
  not_float_entries = dataset_raw.apply(
    lambda row: not isinstance( row[ 'Mean' ], float ) or
                not isinstance( row[ 'Median' ], float ) or
                not isinstance( row[ 'SD' ], float ) or
                not isinstance( row[ 'Window Scale' ], float ),
    axis=1
  )
  not_string_entries = dataset_raw.apply(
    lambda row: not isinstance( row[ 'Criteria' ], str ),
    axis=1
  )

  num_nan_entries = nan_entries.sum()
  num_null_entries = null_entries.sum()
  num_not_string_entries = not_string_entries.sum()
  num_not_float_entries = not_float_entries.sum()

  dataset_raw.dropna( inplace = True )
  final_size = dataset_raw.shape[0]

  # == Log
  log.info( f"Dataset nan entries: {num_nan_entries}" )
  log.info( f"Dataset null entries: {num_null_entries}" )
  log.info( f"Dataset not string entries: {num_not_string_entries}" )
  log.info( f"Dataset not numeric entries: {num_not_float_entries}" )
  log.info( f"Dataset shape: {dataset_raw.shape}" )
  log.info( f"Dataset columns: {dataset_raw.columns}" )
  log.info( f"Dataset describe: \n{dataset_raw.describe()}" )
  log.info( f"Dataset lost entries: {initial_size - final_size}" )

  # todo : better describe of categorical variables

  assert dataset_raw.shape[0] > 0, log.debug( f"Fail to load dataset {dataset_raw} is empty" )
  dataset_raw.to_csv( f"{RESULTS_FOLDER}/{dataset_name_}_raw_df.csv" )

  return dataset_raw
# ==============================================================================
# >> Unit test
if __name__ == "__main__":
  
  import logging as logging

  log = lib.logger.LoggerFactory.configure( level_= logging.DEBUG )
  # read_dataset(  )
  pass