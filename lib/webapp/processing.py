
from pathlib import Path
from lib.processing import process_images_parallel
# ==============================================================================
def run_processing(
    image_list_,
    params_,
    output_path_,
    progress_callback_ = None,
    should_abort_ = None,
  ):
  """
  Streamlit-facing wrapper around lib.processing.process_images_parallel.

  Kept free of any `streamlit` import so it can be unit tested without a
  Streamlit runtime. Ensures output_path_ exists before processing starts.

  Args:
    image_list_ (list[str]): input image file paths
    params_ (dict): processing parameters, same shape as the desktop GUI's
      Parameters_Widget.get_parameters()
    output_path_ (str): output directory path, created if missing
    progress_callback_ (callable, optional): forwarded to
      process_images_parallel
    should_abort_ (callable, optional): forwarded to process_images_parallel

  Returns:
    dict: {"processed": int, "errors": list[tuple[str, str]], "aborted": bool}
  """
  
  Path( output_path_ ).mkdir( parents=True, exist_ok=True )

  return process_images_parallel(
    image_list_,
    params_,
    output_path_,
    progress_callback_ = progress_callback_,
    should_abort_ = should_abort_,
  )
