from turtle import color

from pyparsing import alphas
import lib as lib 
import matplotlib.pyplot as plt
# ==============================================================================
RESULTS_FOLDER = "./results/plots"
# ==============================================================================
lib.logger.LoggerFactory.configure()
log = lib.logger.LoggerFactory.get_logger()
# ==============================================================================
def plot_dataset( dataset_, dataset_name_ ):

  unique_labels = dataset_[ 'Criteria' ].unique()
  numerical_cols = dataset_.select_dtypes( include = [ 'number' ] ).columns
  numerical_cols = numerical_cols.drop('Window Scale', errors='ignore')

  for label in unique_labels:

    label_df = dataset_[ dataset_[ 'Criteria' ] == label ]

    for col in numerical_cols:

      avg_df = label_df.groupby('Window Scale')[ col ].mean().reset_index()
      sd_df = label_df.groupby('Window Scale')[ col ].std().reset_index()

      fig, ax = plt.subplots(figsize=(10, 6))

      # == Average & Standard Deviation
      ax.errorbar(
        avg_df[ 'Window Scale' ],
        avg_df[ col ],
        yerr=sd_df[ col ],
        fmt='o-',
        color='red',
        ecolor='black',
        capsize=5,
        label=f' mean ± std'
      )

      # == Series
      label_df.plot(
        kind='scatter',
        x='Window Scale',
        y=col,
        label=f'series data',
        color='blue',
        alpha=0.5,
        ax=ax,
      )

      ax.grid( True, alpha=0.3,linestyle='--', zorder=-1 )
      ax.set_axisbelow(True)
      plt.title( f"{dataset_name_} - {label}" )
      plt.xlabel( "Window Scale" )
      plt.ylabel( col )
      plt.legend( )
      plt.tight_layout( )
      # plt.show( )
      plt.savefig( f"{RESULTS_FOLDER}/{dataset_name_}_{label}_{col}.png" )
      plt.close( )
      

# ==============================================================================
# >> Unit test
if __name__ == "__main__":
  # plot_dataset(  )
  pass