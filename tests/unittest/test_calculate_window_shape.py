import pytest
from lib.auto_roi import calculate_window_shape
# ==============================================================================
class Fake_Image:
  def __init__( self, shape_ ):
    self.shape = shape_
    self.ndim = len( shape_ )
# ==============================================================================
def test_window_is_square_from_smallest_dimension():
  window_size, jump_step = calculate_window_shape(
    Fake_Image( ( 1000, 2000 ) ), 0.25, 0.02
  )

  assert window_size == ( 250, 250 )
  assert jump_step == ( 5, 5 )
# ==============================================================================
@pytest.mark.parametrize( "shape_", [ ( 2000, 1000 ), ( 1000, 2000 ) ] )
def test_window_is_orientation_independent( shape_ ):
  window_size, _ = calculate_window_shape( Fake_Image( shape_ ), 0.1, 0.02 )

  assert window_size == ( 100, 100 )
# ==============================================================================
def test_window_on_large_real_dimensions():
  window_size, jump_step = calculate_window_shape(
    Fake_Image( ( 14276, 18956 ) ), 0.005, 0.02
  )

  assert window_size == ( 71, 71 )
  assert jump_step == ( 1, 1 )
# ==============================================================================
def test_window_keeps_channel_axis():
  window_size, _ = calculate_window_shape(
    Fake_Image( ( 400, 600, 3 ) ), 0.5, 0.1
  )

  assert window_size == ( 200, 200, 3 )
# ==============================================================================
def test_window_rounding_to_zero_raises():
  with pytest.raises( AssertionError ):
    calculate_window_shape( Fake_Image( ( 50, 80 ) ), 0.005, 0.02 )
# ==============================================================================
def test_window_size_on_real_image( sample_image_uint8 ):
  window_size, jump_step = calculate_window_shape( sample_image_uint8, 0.5, 0.1 )

  expected = round( 0.5 * min( sample_image_uint8.shape[ :2 ] ) )

  assert window_size == ( expected, expected )
  assert jump_step == ( round( expected * 0.1 ), round( expected * 0.1 ) )
