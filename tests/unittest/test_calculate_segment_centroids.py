
import numpy as np
from lib.ai_mode import calculate_segment_centroids
# ==============================================================================
def _make_instance_labels():
  labels = np.zeros( ( 20, 20 ), dtype = np.int32 )
  labels[ 0:6, 0:6 ] = 1     # area 36, survives
  labels[ 10, 10 ] = 2       # area 1, dropped by default min_area
  labels[ 14:18, 14:18 ] = 3 # area 16, survives at min_area=10
  return labels
# ==============================================================================
def test_small_instances_are_dropped_by_min_area():
  centroids = calculate_segment_centroids( _make_instance_labels(), min_area_ = 10 )
  assert len( centroids ) == 2
# ==============================================================================
def test_all_instances_survive_when_min_area_is_zero():
  centroids = calculate_segment_centroids( _make_instance_labels(), min_area_ = 0 )
  assert len( centroids ) == 3
# ==============================================================================
def test_background_only_mask_returns_no_centroids():
  labels = np.zeros( ( 10, 10 ), dtype = np.int32 )
  assert calculate_segment_centroids( labels ) == []
# ==============================================================================
def test_centroid_position_matches_region_center():
  labels = np.zeros( ( 20, 20 ), dtype = np.int32 )
  labels[ 2:8, 2:8 ] = 1  # rows/cols 2..7, center at (4.5, 4.5)
  centroids = calculate_segment_centroids( labels, min_area_ = 1 )
  assert len( centroids ) == 1
  row, col = centroids[0]
  assert row == 4.5
  assert col == 4.5
