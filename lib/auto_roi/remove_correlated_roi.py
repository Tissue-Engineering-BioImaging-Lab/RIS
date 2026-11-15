import numpy as np
from lib.log import Logger
from lib.auto_roi.intercept import intercept_mask
from numpy.random import shuffle
from os.path import basename
# ==============================================================================
def select_uncorrelated_indices(
  rows_,
  cols_,
  scores_,
  rank_,
  num_samples_,
  roi_size_,
):
  """
  Greedily select up to num_samples_ non-overlapping candidates from arrays.

  Candidates are ranked by score (or shuffled, for "random"). The ranking is
  stable, so equal scores keep their input order. Every selected candidate
  discards all lower-ranked candidates that intercept it, using one
  vectorized distance computation per selected candidate instead of one
  Python call per pair.

  Args:
    rows_ (np.ndarray): candidate rows, shape (N,)
    cols_ (np.ndarray): candidate cols, shape (N,)
    scores_ (np.ndarray): candidate criteria values, shape (N,)
    rank_ (str): "highest", "lowest" or "random"
    num_samples_ (int): maximum number of candidates to keep
    roi_size_ (int): ROI side in px

  Returns:
    list[int]: indices into the input arrays in selection order

  Raises:
    ValueError: If rank_ is not "highest", "lowest" or "random"
  """
  assert rows_.shape == cols_.shape == scores_.shape, "array shape mismatch"
  assert len( scores_ ) > 0, "No uncorrelated ROI found!"
  assert num_samples_ > 0, "num_samples_ must be positive"

  if rank_ == "highest":
    order = np.argsort( -scores_, kind = "stable" )

  elif rank_ == "lowest":
    order = np.argsort( scores_, kind = "stable" )

  elif rank_ == "random":
    order = np.arange( len( scores_ ) )
    shuffle( order )

  else:
    raise ValueError( "Rank must be 'highest', 'lowest' or 'random'" )

  ranked_rows = rows_[ order ]
  ranked_cols = cols_[ order ]
  discarded = np.zeros( len( order ), dtype = bool )

  selected = [ ]
  position = 0

  while position < len( order ) and len( selected ) < num_samples_:

    position += int( np.argmin( discarded[ position: ] ) )

    if discarded[ position ]:
      break

    selected.append( int( order[ position ] ) )

    if len( selected ) >= num_samples_:
      break

    discarded[ position + 1: ] |= intercept_mask(
      ( ranked_rows[ position ], ranked_cols[ position ] ),
      ranked_rows[ position + 1: ],
      ranked_cols[ position + 1: ],
      roi_size_,
    )
    position += 1

  assert len( selected ) > 0, "No uncorrelated ROI found!"

  return selected
# ==============================================================================
def remove_correlated_roi( roi_dict_, rank_, num_samples_ ):
  """
  Greedily select up to num_samples_ non-overlapping ROIs, ranked by
  criteria value (or shuffled, for "random").

  Dictionary front end of select_uncorrelated_indices: keys are (row, col),
  values are [criteria, window]. The selected entries are returned in
  selection order with their original keys and values.
  """
  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")

  assert len( roi_dict_ ) > 0, "No uncorrelated ROI found!"

  items = list( roi_dict_.items( ) )
  rows = np.array( [ key[ 0 ] for key, _ in items ] )
  cols = np.array( [ key[ 1 ] for key, _ in items ] )
  scores = np.array( [ value[ 0 ] for _, value in items ] )
  roi_window_size = items[ 0 ][ 1 ][ 1 ].shape[ 0 ]

  selected = select_uncorrelated_indices(
    rows, cols, scores, rank_, num_samples_, roi_window_size
  )

  return { items[ i ][ 0 ] : items[ i ][ 1 ] for i in selected }
