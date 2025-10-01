import lib as lib
import pandas as pd
import sklearn as sklearn
# ==============================================================================
RESULTS_FOLDER = "./results/stats"
# ==============================================================================
lib.logger.LoggerFactory.configure()
log = lib.logger.LoggerFactory.get_logger()
# ==============================================================================
def standardize_dataset( dataset_, dataset_name_  ):

  unique_labels = dataset_[ 'Criteria' ].unique()

  numerical_cols = dataset_.select_dtypes( include = ['number'] ).columns
  numerical_cols = numerical_cols.drop('Window Scale', errors='ignore')

  rescaler = sklearn.preprocessing.StandardScaler()

  label_dfs = []

  for label in unique_labels:

    label_df = dataset_[ dataset_[ 'Criteria' ] == label ]

    label_df[ numerical_cols ] = rescaler.fit_transform(
      label_df[  numerical_cols ]
    )
    label_dfs.append( label_df )

  dataset_ = pd.concat( [label_df for label_df in label_dfs ] )
  dataset_.reset_index( drop = True, inplace = True )
  
  log.info( f"Standardized Dataset describe: \n{dataset_.describe()}" )

  dataset_.to_csv( f"{RESULTS_FOLDER}/{dataset_name_}_clean_df.csv" )

  return dataset_

# ==============================================================================
# >> Unit test
if __name__ == "__main__":
  # standardize_dataset(  )
  pass