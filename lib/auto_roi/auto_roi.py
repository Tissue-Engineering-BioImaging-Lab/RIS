
import os as os 
import lib as lib
# ==============================================================================
def auto_roi( image_path_, arg_, ouptut_folder_ ):
  try:
    image = lib.image_process.load_any_image( image_path_)

  except Exception as e:
    print( f"Error: {e}. Unable to load image from {image_path_}." )
    raise e

  image_filename_ = image_path_.split( "/" )[-1]
  output_filename_ = os.path.join( ouptut_folder_,image_filename_ )
  
  results_list = lib.auto_roi.calculate_auto_roi( image, arg_, output_filename_ )

  return results_list