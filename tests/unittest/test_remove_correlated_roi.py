
import numpy as np
import pytest
from lib.auto_roi import remove_correlated_roi
# ==============================================================================
def _make_roi_dict():
  window = np.zeros( ( 4, 4 ), dtype = np.uint8 )
  return {
    ( 0, 0 ): [ 1.0, window ],
    ( 100, 100 ): [ 5.0, window ],
    ( 200, 200 ): [ 3.0, window ],
  }
# ==============================================================================
def test_highest_rank_orders_by_descending_criteria():
  result = remove_correlated_roi( _make_roi_dict(), "highest", 3 )
  scores = [ value[0] for value in result.values() ]
  assert scores == sorted( scores, reverse = True )
  assert max( scores ) == 5.0
# ==============================================================================
def test_lowest_rank_orders_by_ascending_criteria():
  result = remove_correlated_roi( _make_roi_dict(), "lowest", 3 )
  scores = [ value[0] for value in result.values() ]
  assert scores == sorted( scores )
  assert min( scores ) == 1.0
# ==============================================================================
def test_overlapping_rois_are_filtered_out():
  # (0,0) and (1,1) are within roi_size*sqrt(2) of each other and must not
  # both survive; (200,200) is far enough to be an independent candidate.
  window = np.zeros( ( 4, 4 ), dtype = np.uint8 )
  roi_dict = {
    ( 0, 0 ): [ 5.0, window ],
    ( 1, 1 ): [ 4.0, window ],
    ( 200, 200 ): [ 3.0, window ],
  }
  result = remove_correlated_roi( roi_dict, "highest", 3 )
  assert ( 1, 1 ) not in result
  assert ( 0, 0 ) in result
# ==============================================================================
def test_invalid_rank_raises_value_error():
  with pytest.raises( ValueError ):
    remove_correlated_roi( _make_roi_dict(), "sideways", 3 )
# ==============================================================================
def test_random_rank_returns_non_overlapping_subset():
  result = remove_correlated_roi( _make_roi_dict(), "random", 3 )
  assert len( result ) > 0
  assert set( result ).issubset( _make_roi_dict().keys() )
# ==============================================================================
def test_always_returns_at_least_one_roi():
  result = remove_correlated_roi( _make_roi_dict(), "highest", 3 )
  assert len( result ) > 0
