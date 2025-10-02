
import lib as lib
import lib.auto_roi
# ==============================================================================
def auto_roi( image_list_, arg_, file_name_ ):

  assert len( image_list_) >= 1, f"""
  Logic error while calculating auto-roi! Only one image should be passed at the
  time. This error most likely occured because the user call auto-roi multiple
  times!
  """

  image = image_list_[0]
  results_list = lib.auto_roi.calculate_auto_roi(image, arg_, file_name_ )

  return results_list