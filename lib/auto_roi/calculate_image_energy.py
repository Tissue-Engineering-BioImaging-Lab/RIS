
from numpy import mean
from lib.log import Logger
from os.path import basename
# ==============================================================================
def calculate_image_energy( window_ ):
  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")

  image_energy = mean( window_**2 )
  
  return image_energy
