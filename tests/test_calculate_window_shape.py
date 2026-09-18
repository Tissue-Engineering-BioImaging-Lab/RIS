
from lib.auto_roi import calculate_window_shape
# ==============================================================================
def test_window_size_scales_with_scale_and_image_shape():
  image_shape = ( 1000, 2000 )

  class Fake_Image:
    shape = image_shape
    ndim = 2

  window_size, jump_step = calculate_window_shape( Fake_Image(), 0.25, 0.02 )

  assert window_size == ( 250, 500 )
  assert jump_step == ( 5, 10 )
# ==============================================================================
def test_window_size_on_real_image( sample_image_uint8 ):
  window_size, jump_step = calculate_window_shape( sample_image_uint8, 0.5, 0.1 )

  expected_x = round( 0.5 * sample_image_uint8.shape[0] )
  expected_y = round( 0.5 * sample_image_uint8.shape[1] )

  assert window_size == ( expected_x, expected_y )
  assert jump_step == ( round( expected_x * 0.1 ), round( expected_y * 0.1 ) )
