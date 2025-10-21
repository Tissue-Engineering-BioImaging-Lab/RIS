
# ! This tries to bypass some of the useless imports of aicsimageio, but there
# ! are more submodules lingering in the background of aicsimageio.
# __import__('os').environ['XSDATA_NO_HOOKS'] = '1'
from lib.log import (
  Logger
)
# ! This is one of the worst modules that I've ever seen in python history
# ! This shit calls multiple submodules that have no relation with image processing
# ! creating a huge amount of dependencies that are not used but calles. This
# ! results in a very slow and unoptimized code and more important building 
# ! standalone software.
# from aicsimageio.aics_image import AICSImage
from pylibCZIrw import czi as pyczi
from os.path import basename
# ==============================================================================
def load_czi_image( image_file_path_ ):
  log = Logger.get_logger()
  log.debug(f"Entering {basename(__file__)}")
  """
  Load a CZI image using AICSImage module.
  """

  if not image_file_path_.endswith( ".czi" ):
    log.error( f"Error: {image_file_path_} is not a valid czi file." )
    Logger.flush_all()
    raise ValueError(f"{image_file_path_} is not a valid czi file.")

  try:
    log.debug( f"Loading image: {image_file_path_}" )
    Logger.flush_all()
    czi_image = pyczi.CziReader( image_file_path_ )
    image_channel_1 = czi_image.read(plane={'C': 0, 'Z': 0, 'T': 0})

  except Exception as e:
    log.error( f"Error: {e}. Unable to load image from {image_file_path_}." )
    Logger.flush_all()
    return

  return image_channel_1
# ==============================================================================