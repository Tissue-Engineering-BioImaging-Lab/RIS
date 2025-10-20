
from numpy import mean
from lib.log import Logger
from os.path import basename
# ==============================================================================
def calculate_image_energy( window_ ):
  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")
  # ! What was in mind head when I implemented this ???
  # edges_x = ski.filters.sobel_h( window_ )
  # edges_y = ski.filters.sobel_v( window_ )

  # image_energy = np.sum( np.sqrt(edges_x**2 + edges_y**2) )
  # !
  
  image_energy = mean( window_**2 )
  
  return image_energy
  # ! Check if the definition is correct