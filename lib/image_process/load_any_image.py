
import lib
import skimage as ski
# ==============================================================================
def load_any_image( path_to_file ):

  log = lib.logger.LoggerFactory.get_logger()

  image_format = path_to_file.split(".")[-1]
  image = None

  if image_format == "tif":
    try:
      image = lib.image_process.load_tif_image( path_to_file )
    except Exception as e:
      log.error( f"Error: {e}. Unable to load image from {path_to_file}." )
  
  elif image_format == "jpg":
    try:
      image = ski.io.imread( path_to_file, as_gray = True )
    except Exception as e:
      log.error( f"Error: {e}. Unable to load image from {path_to_file}." )

  elif image_format == "png":
    try:
      image = ski.io.imread( path_to_file, as_gray = True )
    except Exception as e:
      log.error( f"Error: {e}. Unable to load image from {path_to_file}." )

  else:
    log.error( f"Unable to load image from {path_to_file}." )
    exit(1)
  
  try:
    image = lib.image_process.convert_to_8_bit( image )
  except Exception as e:
    log.error( f"Error  {e}. unable to convert image to 8-bit." )
  
  return image if image is not None else exit(1)
# ==============================================================================