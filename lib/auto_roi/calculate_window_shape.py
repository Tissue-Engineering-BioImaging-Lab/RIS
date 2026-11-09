
from lib.log import Logger
from os.path import basename
# ==============================================================================
def calculate_window_shape( image_ , scale_=0.25, jump_=0.02 ):
  '''
    Returns the optimal window size and jump step.

    The window is a square. Its side is the scale applied to the smallest
    image dimension, so the same fraction yields the same ROI on landscape
    and portrait images. The jump step is the jump fraction applied to the
    window side.
  '''
  
  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")

  smallest_dimension = min( image_.shape[0], image_.shape[1] )
  side = int( round( scale_ * smallest_dimension ) )

  assert side >= 1, (
    f"window scale {scale_} on smallest dimension {smallest_dimension} px "
    "rounds to a window of 0 px"
  )

  window_size = (
    side,
    side,
    image_.shape[2] if image_.ndim == 3 else None
  )
  
  window_size = tuple( d for d in window_size if d is not None )

  jump_step = (
    int(round(window_size[0]*jump_)),
    int(round(window_size[0]*jump_))
  )
  
  log.debug(f"Image Resolution: ({image_.shape})")
  log.debug(f"Window Scale: {scale_} of {smallest_dimension} px")
  log.debug(f"Window Size: {window_size}")
  log.debug(f"Window Jump-Step: {jump_step}")

  return window_size, jump_step
# ==============================================================================