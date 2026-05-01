
from numpy import mean, float32
from lib.log import Logger
from os.path import basename
# ==============================================================================
def calculate_image_energy( window_ ):
  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")
  
  # convert window to dtyp.float to avoid memory overflow
  image_normalized = window_.astype( float32 ) / 255.0
  image_energy = mean( image_normalized**2 )
  
  return image_energy/255
