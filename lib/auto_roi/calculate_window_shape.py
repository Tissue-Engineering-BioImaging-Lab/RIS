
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
  
  square_shape = min( image_.shape )
  size_x = int( round( scale_x * square_shape ) )
  size_y = int( round( scale_y * square_shape ) )

  window_size = (
    size_x,
    size_y,
    image_.shape[2] if image_.ndim == 3 else None
  )
  
  window_size = tuple( d for d in window_size if d is not None )

  jump_step = (
    int(round(window_size[0]*jump_)),
    int(round(window_size[1]*jump_))
  )
  
  log.debug(f"Image Resolution: ({image_.shape})")
  log.debug(f"Window Scale: ({scale_x}, {scale_y})")
  log.debug(f"Window Size: {window_size}")
  log.debug(f"Window Jump-Step: {jump_step}")

  return window_size, jump_step
# ==============================================================================