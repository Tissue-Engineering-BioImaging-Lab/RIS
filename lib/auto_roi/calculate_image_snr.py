
from numpy import mean, std
from lib.log import Logger
from os.path import basename
# ==============================================================================
def calculate_image_snr( window_ ):
  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")
  avg_int = mean( window_ )
  std_int = std( window_ )

  image_snr = float( avg_int**2 /std_int**2 ) if std_int != 0.0 else 0.0

  return image_snr
# ==============================================================================