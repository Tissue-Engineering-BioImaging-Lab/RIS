
from lib.image_process import (
  convert_to_8_bit,
  load_tif_image
)
from lib.log import Logger
from skimage.io import (
  imread,
)
# ==============================================================================
def load_any_image( path_to_file ):
  log = Logger.get_logger()

  image_format = path_to_file.split(".")[-1]
  image = None
  
  if image_format == "tif":
    try:
      log.debug( f"Loading image: {path_to_file}" )
      Logger.flush_all()
      image = load_tif_image( path_to_file )
      
    except Exception as e:
      log.error( f"Error: {e}. Unable to load image from {path_to_file}." )
      Logger.flush_all()
      return e
  
  elif image_format == "jpg":
    try:
      log.debug( f"Loading image: {path_to_file}" )
      Logger.flush_all()
      image = imread( path_to_file, as_gray = True )
      
    except Exception as e:
      log.error( f"Error: {e}. Unable to load image from {path_to_file}." )
      Logger.flush_all()
      return e

  elif image_format == "png":
    try:
      log.debug( f"Loading image: {path_to_file}" )
      Logger.flush_all()
      image = imread( path_to_file, as_gray = True )
      
    except Exception as e:
      log.error( f"Error: {e}. Unable to load image from {path_to_file}." )
      Logger.flush_all()
      return e

  # todo: implement method for reading .nd2 (Nikon) and .vsi (Olympus) image formats

  else:
    log.error( f"Unsupported image format: {image_format}" )
    return Exception( f"Unsupported image format: {image_format}" )
  
  try:
    log.debug( f"Converting image to 8-bit" )
    Logger.flush_all()
    image = convert_to_8_bit( image )
    
  except Exception as e:
    log.error( f"Error  {e}. unable to convert image to 8-bit." )
    Logger.flush_all()
    return e
  
  return image
# ==============================================================================