
import os as os
import lib as lib
from lib.log import Logger
from skimage.io import imread
# ==============================================================================
def load_any_image( path_to_file_ ):
  
  log = Logger.get_logger()
  log.debug( f"Entering { os.path.basename( __file__ ) }" )
  
  path_to_file = os.path.abspath( path_to_file_ )
  
  image_format = os.path.basename( path_to_file ).split(".")[-1]
  image = None

  if image_format == "tif" or image_format == "tiff":
    try:
      log.debug( f"Loading image: { path_to_file }" )
      Logger.flush_all()
      image = lib.image_process.load_tif_image( path_to_file )

    except Exception as e:
      log.error( f"Error: {e}. Unable to load image from {path_to_file}." )
      Logger.flush_all()
      return None

  elif image_format == "jpg":
    try:
      log.debug( f"Loading image: {path_to_file}" )
      Logger.flush_all()
      image = imread( path_to_file, as_gray = True )
      
    except Exception as e:
      log.error( f"Error: {e}. Unable to load image from {path_to_file}." )
      Logger.flush_all()
      return None

  elif image_format == "png":
    try:
      log.debug( f"Loading image: {path_to_file}" )
      Logger.flush_all()
      image = imread( path_to_file, as_gray = True )
      
    except Exception as e:
      log.error( f"Error: {e}. Unable to load image from {path_to_file}." )
      Logger.flush_all()
      return None

  # todo: implement method for reading .nd2 (Nikon) and .vsi (Olympus) image formats

  else:
    log.error( f"Unsupported image format: {image_format}" )
    Logger.flush_all()
    return 
  
  assert image is not None, log.error( f"Unable to load image from {path_to_file}." )
  
  try:
    log.debug( f"Converting image to 8-bit" )
    Logger.flush_all()
    image = lib.image_process.convert_to_8_bit( image )
    
  except Exception as e:
    log.error( f"Error  {e}. unable to convert image to 8-bit." )
    Logger.flush_all()
    return None
  

  assert image is not None, log.error( f"Unable to convert image to 8-bit." )
  
  return image
# ==============================================================================