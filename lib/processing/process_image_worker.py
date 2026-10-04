
from lib.auto_roi import auto_roi
from lib.constants import Parameter_Constants
from threadpoolctl import threadpool_limits
# ==============================================================================
def process_image_worker(
    image_file_,
    params_,
    output_path_,
  ):
  """
  Isolated worker function for parallel image processing.

  Picklable module-level function so it can be submitted to a
  ProcessPoolExecutor from any frontend (desktop, web, batch CLI).

  Each call runs inside its own process, one of possibly many siblings
  spawned by process_images_parallel. Left unchecked, every one of those
  processes would let its BLAS backend (OpenBLAS/MKL, used under the
  hood by numpy/scipy/scikit-image) spin up a thread pool sized to ALL
  visible CPU cores, oversubscribing the machine by a factor of
  num_workers. threadpool_limits(1) pins this process's BLAS calls to a
  single thread for the duration of the computation, so the only
  parallelism in play is the one ProcessPoolExecutor already provides.

  Dispatches to lib.auto_roi.auto_roi (saris-classic, sliding-window) or
  lib.ai_mode.ai_mode (saris-ai-mode, segmentation-guided) based on
  params_["saris_mode"] - the single choke point shared by the desktop
  GUI, webapp and batch CLI, so the mode toggle applies to all three.

  lib.ai_mode is imported here, not at module level: it costs real time
  to import (torch + micro-sam's own import chain), a cost classic-mode
  calls - the common case, and the only one every worker process pays on
  import - should never have to pay just because this module exists.
  """
  try:
    saris_mode = str( params_.get( "saris_mode", Parameter_Constants.SARIS_MODE_CLASSIC ) )

    if saris_mode == Parameter_Constants.SARIS_MODE_AI:
      from lib.ai_mode import ai_mode
      engine = ai_mode
    else:
      engine = auto_roi

    with threadpool_limits( limits=1 ):
      engine( image_file_, params_, output_path_ )
    return ( "success", image_file_, None )

  except Exception as e:
    return ( "error", image_file_, str( e ) )
