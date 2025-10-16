
from ast import Name
import lib
import skimage as ski
# ==============================================================================
def load_any_image( path_to_file ):

  log = lib.logger.LoggerFactory.get_logger()

  image_format = path_to_file.split(".")[-1]
  image = None
  print()
  if image_format == "tif":
    try:
      image = lib.image_process.load_tif_image( path_to_file )
    except Exception as e:
      log.error( f"Error: {e}. Unable to load image from {path_to_file}." )
      return e
  
  elif image_format == "jpg":
    try:
      image = ski.io.imread( path_to_file, as_gray = True )
    except Exception as e:
      log.error( f"Error: {e}. Unable to load image from {path_to_file}." )
      return e

  elif image_format == "png":
    try:
      image = ski.io.imread( path_to_file, as_gray = True )
    except Exception as e:
      log.error( f"Error: {e}. Unable to load image from {path_to_file}." )
      return e

  else:
    return Exception( f"Unsupported image format: {image_format}" )
  
  try:
    image = lib.image_process.convert_to_8_bit( image )
    
  except Exception as e:
    log.error( f"Error  {e}. unable to convert image to 8-bit." )
    return e
  
  return image
# ==============================================================================