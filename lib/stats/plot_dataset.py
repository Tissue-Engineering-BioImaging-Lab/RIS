import os as os 
from lib.log import Logger
__import__("matplotlib").use('Agg')
import matplotlib.pyplot as plt
# ==============================================================================
def plot_dataset( dataset_, dataset_name_, output_folder_ ):

  log = Logger.get_logger()

  unique_criterias = dataset_[ 'Criteria' ].unique()
  numerical_cols = dataset_.select_dtypes( include = [ 'number' ] ).columns
  numerical_cols = numerical_cols.drop('Window Scale', errors='ignore')
  
  # >> List of high contrast colors against white bg
  colors = [
  "blue", "blueviolet", "brown", "cadetblue",
  "chocolate", "cornflowerblue", "crimson", "cyan",
  "darkblue", "darkcyan", "darkgoldenrod", "darkgray", "darkgreen",
  "darkgrey", "darkkhaki", "darkmagenta", "darkolivegreen",
  "darkorange", "darkorchid", "darkred", "darksalmon", "darkseagreen",
  "darkslateblue", "darkslategray", "darkturquoise", "darkviolet",
  "deeppink", "deepskyblue", "dimgray", "dimgrey", "dodgerblue",
  "firebrick", "forestgreen", "fuchsia", "gold", "goldenrod",
  "gray", "green", "greenyellow", "grey", "hotpink", "indianred",
  "indigo", "khaki", "maroon", "mediumaquamarine", "mediumblue",
  "mediumorchid", "mediumpurple", "mediumseagreen", "mediumslateblue",
  "mediumspringgreen", "mediumturquoise", "mediumvioletred",
  "midnightblue", "mistyrose", "navy", "olive", "olivedrab",
  "orange", "orangered", "orchid", "peru", "pink", "plum", "purple",
  "rebeccapurple", "red", "rosybrown", "royalblue", "saddlebrown",
  "salmon", "sandybrown", "seagreen", "sienna", "silver", "skyblue",
  "slateblue", "slategray", "snow", "springgreen", "steelblue",
  "tan", "teal", "thistle", "tomato", "turquoise", "violet", "wheat",
  "yellowgreen"
  ]
  
  for criteria_idx, criteria in enumerate( unique_criterias ):
    
    criteria_df = dataset_[ dataset_[ 'Criteria' ] == criteria ].sort_values( by = 'Window Scale' )
    color_dict = { 
      filename: [ index, colors[ index ] ] for index, filename in enumerate( criteria_df[ 'label' ].unique() )
    }

    for col in numerical_cols:

      avg_df = criteria_df.groupby('Window Scale')[ col ].mean().reset_index()
      sd_df = criteria_df.groupby('Window Scale')[ col ].std().reset_index()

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
      for label_idx, label in enumerate( criteria_df[ 'label' ].unique() ):
        criteria_df.loc[ criteria_df[ 'label' ] == label, : ].plot(
          kind='line',
          linestyle='--',
          marker='o',
          x='Window Scale',
          y=col,
          color= color_dict[ label ][1],
          alpha=0.3,
          ax=ax,
          label='',
          legend=False
        )
        
      ax.plot(
        [],
        [],
        linestyle='--',
        marker='o',
        color='gray',
        alpha=0.3,
        label='Image Series'
      )
      os.makedirs(f"{output_folder_}/{dataset_name_}", exist_ok=True )
      
      ax.grid( True, alpha=0.3,linestyle='--', zorder=-1 )
      ax.set_axisbelow(True)
      plt.title( f"{dataset_name_} - {criteria}" )
      plt.xlabel( "Window Scale (%)" )
      plt.ylabel( col )
      plt.legend( )
      plt.tight_layout( )
      # plt.show( )
      plt.savefig( f"{output_folder_}/{dataset_name_}/{dataset_name_}_{criteria}_{col}.png" )
      plt.close( )

# ==============================================================================
# >> Unit test
if __name__ == "__main__":
  # plot_dataset(  )
  pass