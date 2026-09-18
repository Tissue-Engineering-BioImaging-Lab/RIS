
from lib.auto_roi import auto_roi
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
  """

  try:
    auto_roi( image_file_, params_, output_path_ )
    return ( "success", image_file_, None )

  except Exception as e:
    return ( "error", image_file_, str( e ) )
