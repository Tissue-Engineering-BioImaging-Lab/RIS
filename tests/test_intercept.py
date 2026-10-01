
from numpy import sqrt
from lib.auto_roi import intercept
# ==============================================================================
def test_close_rois_intercept():
  assert intercept( ( 0, 0 ), ( 1, 1 ), 10 ) is True
# ==============================================================================
def test_far_rois_do_not_intercept():
  assert intercept( ( 0, 0 ), ( 100, 100 ), 10 ) is False
# ==============================================================================
def test_boundary_uses_sqrt_two_threshold():
  roi_size = 10
  just_inside = roi_size * sqrt( 2 ) - 0.5
  just_outside = roi_size * sqrt( 2 ) + 0.5

  assert intercept( ( 0, 0 ), ( just_inside, 0 ), roi_size ) is True
  assert intercept( ( 0, 0 ), ( just_outside, 0 ), roi_size ) is False
