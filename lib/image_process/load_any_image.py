
import os as os
import skimage as ski
import lib as lib
from PIL.Image import open
from lib.log import Logger
from skimage.io import imread
# ==============================================================================

def load_any_image( path_to_file_ ):
  
  log = Logger.get_logger()
  log.debug( f"Entering { os.path.basename( __file__ ) }" )
  
  path_to_file = os.path.abspath( path_to_file_ )
  
  image = None

  if path_to_file.lower().endswith( ('tif', 'tiff' ) ):
    try:
      log.debug( f"Loading image: { path_to_file }" )
      Logger.flush_all()
      image = open( path_to_file )

    except Exception as e:
      log.error( f"Error: {e}. Unable to load image from {path_to_file}" )
      Logger.flush_all()
      exit( 1 )
      return None

  elif path_to_file.lower().endswith( ('png', 'jpg', 'jpeg') ):
    try:
      log.debug( f"Loading image: {path_to_file}" )
      Logger.flush_all()
      image = imread( path_to_file, as_gray = True )

    except Exception as e:
      log.error( f"Error: {e}. Unable to load image from {path_to_file}." )
      Logger.flush_all()
      exit( 1 )
      return None

  else:
    log.error( f"Unsupported image format: {path_to_file}" )
    Logger.flush_all()
    exit( 1 )
    return None
  
  assert image is not None, log.error( f"Unable to load image from {path_to_file}" )
  
  # ============================================================================
  
  try:
    log.debug( "Converting image to 8-bit" )
    Logger.flush_all()
    image = ski.util.img_as_ubyte(image)
    
  except Exception as e:
    log.error( f"Error  {e}. unable to convert image to 8-bit." )
    Logger.flush_all()
    exit( 1 )
    return None
  
  # ============================================================================

  assert image is not None, log.error( "Unable to convert image to 8-bit" )
  
  return image
# ==============================================================================