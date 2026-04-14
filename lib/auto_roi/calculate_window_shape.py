
from lib.log import Logger
from os.path import basename
# ==============================================================================
def calculate_window_shape( image_ , scale_=0.25, jump_=0.02 ):
  '''
    Returns the optimal window size and jump step
  '''
  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")
  scale_x = scale_
  scale_y = scale_
  
  window_size = ( scale_x * image_.shape[0] , scale_y * image_.shape[1] )
  # jump_step = tuple( max(2, int(x/2)) for x in window_size )

  jump_step = ( int(round(window_size[0]*jump_)), int(round(window_size[1]*jump_)) )
  
  log.debug(f"Image Resolution: ({image_.shape})")
  log.debug(f"Window Scale: ({scale_x}, {scale_y})")
  log.debug(f"Window Size: {window_size}")
  log.debug(f"Window Jump-Step: {jump_step}")

  return window_size, jump_step
# ==============================================================================