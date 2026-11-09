
import numpy as np
from lib.auto_roi import calculate_window_shape, get_criteria_function, intercept
from lib.ai_mode import fill_remaining_rois
# ==============================================================================
def _setup( sample_image_uint8, window_scale = 0.25, jump_step_scale = 0.2 ):
  small_image = np.ascontiguousarray( sample_image_uint8[ 0:300, 0:300 ] )
  window_size, jump_step = calculate_window_shape( small_image, window_scale, jump_step_scale )
  criteria_function = get_criteria_function( "classic-contrast" )
  return small_image, window_size, jump_step, criteria_function
# ==============================================================================
def test_fills_up_to_requested_count_when_nothing_exists_yet( sample_image_uint8 ):
  image, window_size, jump_step, criteria_function = _setup( sample_image_uint8 )

  new_rois = fill_remaining_rois(
    image, { }, window_size, jump_step, criteria_function, "highest", 2
  )

  assert 0 < len( new_rois ) <= 2
# ==============================================================================
def test_never_adds_more_than_num_needed( sample_image_uint8 ):
  image, window_size, jump_step, criteria_function = _setup( sample_image_uint8 )

  new_rois = fill_remaining_rois(
    image, { }, window_size, jump_step, criteria_function, "highest", 1
  )

  assert len( new_rois ) <= 1
# ==============================================================================
def test_excludes_positions_overlapping_existing_rois( sample_image_uint8 ):
  image, window_size, jump_step, criteria_function = _setup( sample_image_uint8 )

  existing_key = ( 0, 0 )
  existing_rois = { existing_key: [ 0.0, image[ 0:window_size[0], 0:window_size[1] ] ] }

  new_rois = fill_remaining_rois(
    image, existing_rois, window_size, jump_step, criteria_function, "highest", 5
  )

  for new_key in new_rois:
    assert not intercept( existing_key, new_key, window_size[0] )
# ==============================================================================
def test_returns_empty_dict_when_existing_rois_cover_the_whole_grid( sample_image_uint8 ):
  image, window_size, jump_step, criteria_function = _setup(
    sample_image_uint8, window_scale = 0.9, jump_step_scale = 0.9
  )
  # A single window this large, centered, intercepts (roi_size*sqrt(2)) every
  # other grid position in a 300x300 crop - nothing should survive to fill.
  existing_rois = { ( 0, 0 ): [ 0.0, image[ 0:window_size[0], 0:window_size[1] ] ] }

  new_rois = fill_remaining_rois(
    image, existing_rois, window_size, jump_step, criteria_function, "highest", 3
  )

  assert new_rois == { }
