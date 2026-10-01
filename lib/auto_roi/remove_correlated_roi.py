
from lib.log import Logger
from lib.auto_roi import intercept
from numpy.random import shuffle
from os.path import basename
# ==============================================================================
def remove_correlated_roi( roi_dict_, rank_, num_samples_ ):
  """
  Greedily select up to num_samples_ non-overlapping ROIs, ranked by
  criteria value (or shuffled, for "random").

  Walks the ranked candidates once, keeping each survivor and marking
  every later candidate that intercepts it as discarded. This is the
  same greedy elimination the previous implementation performed by
  repeatedly sorting into a dict, shallow-copying it every round, and
  diffing the copy against the original to detect "nothing left to
  remove" (relying on CPython's identity-shortcut in dict/list equality
  to avoid ever actually comparing the numpy ROI arrays). That approach
  allocated a new dict on every one of up to N rounds; here a single
  ranked list plus one boolean "discarded" array replaces all of that
  per-round cloning with O(1)-per-step bookkeeping.
  """
  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")

  if rank_ in ( "highest", "lowest" ):
    ranked_items = sorted(
      roi_dict_.items(),
      key = lambda item: item[1][0],
      reverse = ( rank_ == "highest" ),
    )

  elif rank_ == "random":
    ranked_items = list( roi_dict_.items() )
    shuffle( ranked_items )

  else:
    raise ValueError( "Rank must be 'highest', 'lowest' or 'random'" )

  roi_window_size = ranked_items[0][1][1].shape[0]
  discarded = [ False ] * len( ranked_items )

  final_result_window = {}

  for i, ( current_key, current_value ) in enumerate( ranked_items ):

    if discarded[ i ]:
      continue

    final_result_window[ current_key ] = current_value

    if len( final_result_window ) >= num_samples_:
      break

    for j in range( i + 1, len( ranked_items ) ):

      if discarded[ j ]:
        continue

      next_key = ranked_items[ j ][0]

      if intercept( current_key, next_key, roi_window_size ):
        discarded[ j ] = True

  assert len( final_result_window ) > 0, "No uncorrelated ROI found!"
  return final_result_window
