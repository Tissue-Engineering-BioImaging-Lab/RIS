
from lib.ai_mode import calculate_roi_from_centroid
# ==============================================================================
def test_centroid_away_from_edges_is_centered():
  row, col = calculate_roi_from_centroid(
    centroid_ = ( 50, 50 ),
    window_size_ = ( 10, 10 ),
    image_shape_ = ( 100, 100 ),
  )
  assert ( row, col ) == ( 45, 45 )
# ==============================================================================
def test_centroid_near_top_left_edge_clips_to_zero():
  row, col = calculate_roi_from_centroid(
    centroid_ = ( 1, 1 ),
    window_size_ = ( 10, 10 ),
    image_shape_ = ( 100, 100 ),
  )
  assert row == 0
  assert col == 0
# ==============================================================================
def test_centroid_near_bottom_right_edge_clips_to_max():
  row, col = calculate_roi_from_centroid(
    centroid_ = ( 99, 99 ),
    window_size_ = ( 10, 10 ),
    image_shape_ = ( 100, 100 ),
  )
  assert row == 90
  assert col == 90
# ==============================================================================
def test_returned_window_always_fits_inside_image():
  for centroid in [ ( 0, 0 ), ( 5, 95 ), ( 95, 5 ), ( 50, 50 ) ]:
    row, col = calculate_roi_from_centroid(
      centroid_ = centroid,
      window_size_ = ( 20, 20 ),
      image_shape_ = ( 100, 100 ),
    )
    assert 0 <= row <= 100 - 20
    assert 0 <= col <= 100 - 20
