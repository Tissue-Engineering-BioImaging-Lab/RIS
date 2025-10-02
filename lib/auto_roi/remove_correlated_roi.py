
import copy as copy
import lib as lib 
# ==============================================================================
def remove_correlated_roi( roi_dict_, rank_, num_samples_ ):

  # ! ROI with best and worst criterias

  sorted_window = dict(
    {
      key: value for key, value in sorted(
        roi_dict_.items(),
        key = lambda criteria: criteria[1][0],
        reverse = rank_
      )
    }
  )

  current_key = next( iter( sorted_window ) )
  current_value = sorted_window[ current_key ]

  final_result_window = {}
  final_result_window[ current_key ] = current_value
  
  current_window = current_value[1]
  roi_window_size = current_window.shape[0]
  
  copy_sorted_window = copy.deepcopy( sorted_window )

  while len( sorted_window ) > 0 :

    for next_key, next_value in sorted_window.items():
      
      copy_sorted_window.pop( next_key )
      
      if not lib.auto_roi.intercept( current_key, next_key, roi_window_size ):
        
        copy_sorted_window[ next_key ] = next_value

    # If i didn't pop any next_key from the current copy_sorted_window, it means
    # that there no more non-intercepted roi.
    if sorted_window == copy_sorted_window:
      break
    
    sorted_window = copy.deepcopy( copy_sorted_window )

    # If I have don't enough samples and I still have ROI to evaluate wihtin 
    # sorted_window I move the current to the next and repeat the process.
    if len( final_result_window ) < num_samples_ and len( sorted_window ) > 0:
      final_result_window[ current_key ] = current_value
      current_key = next( iter( sorted_window ) )
      current_value = sorted_window[ current_key ]

  assert len( final_result_window ) > 0, "No uncorrelated ROI found!"
  return final_result_window