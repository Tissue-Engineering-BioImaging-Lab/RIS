import numpy as np
import pytest
from lib.auto_roi import intercept, select_uncorrelated_indices
# ==============================================================================
def _reference_selection( rows_, cols_, scores_, rank_, num_samples_, size_ ):
  """Copy of the previous per-pair algorithm, kept as the oracle."""
  items = list( enumerate( zip( rows_.tolist( ), cols_.tolist( ), scores_ ) ) )
  ranked = sorted( items, key = lambda i: i[ 1 ][ 2 ], reverse = rank_ == "highest" )
  discarded = [ False ] * len( ranked )
  selected = [ ]
  for i, ( index, ( row, col, _ ) ) in enumerate( ranked ):
    if discarded[ i ]:
      continue
    selected.append( index )
    if len( selected ) >= num_samples_:
      break
    for j in range( i + 1, len( ranked ) ):
      if not discarded[ j ] and intercept( ( row, col ), ranked[ j ][ 1 ][ :2 ], size_ ):
        discarded[ j ] = True
  return selected
# ==============================================================================
@pytest.mark.parametrize( "rank", [ "highest", "lowest" ] )
@pytest.mark.parametrize( "seed", [ 0, 1, 2, 3 ] )
def test_matches_reference_on_random_candidates( rank, seed ):
  generator = np.random.default_rng( seed )
  rows = generator.integers( 0, 400, size = 600 )
  cols = generator.integers( 0, 400, size = 600 )
  scores = np.round( generator.random( 600 ), 2 )
  actual = select_uncorrelated_indices( rows, cols, scores, rank, 5, 40 )
  assert actual == _reference_selection( rows, cols, scores, rank, 5, 40 )
# ==============================================================================
def test_ties_keep_input_order():
  rows = np.array( [ 0, 1000, 2000 ] )
  cols = np.array( [ 0, 1000, 2000 ] )
  scores = np.array( [ 1.0, 1.0, 1.0 ] )
  assert select_uncorrelated_indices( rows, cols, scores, "highest", 3, 10 ) == [ 0, 1, 2 ]
  assert select_uncorrelated_indices( rows, cols, scores, "lowest", 3, 10 ) == [ 0, 1, 2 ]
# ==============================================================================
def test_returns_fewer_than_requested_when_candidates_overlap():
  rows = np.array( [ 0, 1, 2 ] )
  cols = np.array( [ 0, 1, 2 ] )
  scores = np.array( [ 3.0, 2.0, 1.0 ] )
  assert select_uncorrelated_indices( rows, cols, scores, "highest", 5, 50 ) == [ 0 ]
# ==============================================================================
def test_random_rank_is_seed_reproducible_and_non_overlapping():
  rows = np.arange( 0, 1000, 100 )
  cols = np.arange( 0, 1000, 100 )
  scores = np.zeros( 10 )
  np.random.seed( 7 )
  first = select_uncorrelated_indices( rows, cols, scores, "random", 4, 10 )
  np.random.seed( 7 )
  second = select_uncorrelated_indices( rows, cols, scores, "random", 4, 10 )
  assert first == second
  assert len( set( first ) ) == len( first ) == 4
# ==============================================================================
def test_invalid_rank_raises_value_error():
  one = np.array( [ 0 ] )
  with pytest.raises( ValueError ):
    select_uncorrelated_indices( one, one, np.array( [ 1.0 ] ), "sideways", 1, 10 )
# ==============================================================================
def test_empty_candidates_raise_assertion():
  empty = np.array( [], dtype = np.int64 )
  with pytest.raises( AssertionError ):
    select_uncorrelated_indices( empty, empty, empty.astype( float ), "highest", 1, 10 )
