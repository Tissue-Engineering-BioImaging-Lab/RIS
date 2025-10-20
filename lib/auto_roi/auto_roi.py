
from lib.log import (
  Logger
)
from lib.image_process import (
  load_any_image
)
# ! What The Feak
# from lib.auto_roi import (
#   calculate_auto_roi
# )
import lib as lib
from os.path import join, basename
# ==============================================================================
def auto_roi( image_path_, arg_, ouptut_folder_ ):
  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")
  try:
    log.debug( f"Processing image: {image_path_}" )
    Logger.flush_all()
    image = load_any_image( image_path_)

  except Exception as e:
    log.debug( f"Error: {e}. Unable to load image from {image_path_}." )
    Logger.flush_all()
    return

  image_filename_ = image_path_.split( "/" )[-1]
  output_filename_ = join( ouptut_folder_,image_filename_ )

  try:
    log.debug( f"Processing image: {image_filename_}" )
    Logger.flush_all()
    results_list = lib.auto_roi.calculate_auto_roi( image, arg_, output_filename_ )

  except Exception as e:
    log.debug( f"Error: {e}. Unable to process image: {image_filename_}" )
    Logger.flush_all()
    return

  return results_list