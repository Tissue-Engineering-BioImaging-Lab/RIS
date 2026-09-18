
from lib.log import Logger
from lib.auto_roi import intercept
from numpy.random import shuffle
from copy import copy
from os.path import basename
# ==============================================================================
def remove_correlated_roi( roi_dict_, rank_, num_samples_ ):
  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")
  # ! ROI with best and worst criterias
  if rank_ in [ "highest", "lowest" ]:
    organized_window = dict(
      {
        key: value for key, value in sorted(
          roi_dict_.items(),
          key = lambda criteria: criteria[1][0],
          reverse = ( rank_ == "highest" )
        )
      }
    )

  elif rank_ in [ "random" ]:
    aux = list( roi_dict_.items() )
    shuffle( aux )
    organized_window = dict( aux ) 

  else:
    raise ValueError( "Rank must be 'highest', 'lowest' or 'random'" )

  current_key = next( iter( organized_window ) )
  current_value = organized_window[ current_key ]

  final_result_window = {}
  final_result_window[ current_key ] = current_value
  
  current_window = current_value[1]
  roi_window_size = current_window.shape[0]
  
  copy_organized_window = copy( organized_window )

  while len( organized_window ) > 0 :

    for next_key, next_value in organized_window.items():
      
      copy_organized_window.pop( next_key )
      
      if not intercept( current_key, next_key, roi_window_size ):
        
        copy_organized_window[ next_key ] = next_value

    # If i didn't pop any next_key from the current copy_organized_window, it means
    # that there no more non-intercepted roi.
    if organized_window == copy_organized_window:
      break
    
    organized_window = copy( copy_organized_window )

    # If I have don't enough samples and I still have ROI to evaluate wihtin 
    # organized_window I move the current to the next and repeat the process.
    if len( final_result_window ) < num_samples_ and len( organized_window ) > 0:
      final_result_window[ current_key ] = current_value
      current_key = next( iter( organized_window ) )
      current_value = organized_window[ current_key ]

  assert len( final_result_window ) > 0, "No uncorrelated ROI found!"
  return final_result_window