
from concurrent.futures import ProcessPoolExecutor, as_completed
import multiprocessing as mp
from os import environ
from lib.processing.process_image_worker import process_image_worker
# ==============================================================================
DEFAULT_PERCENT_THREADS = 0.75
BLAS_THREAD_ENV_VARS = (
  "OMP_NUM_THREADS",
  "OPENBLAS_NUM_THREADS",
  "MKL_NUM_THREADS",
  "VECLIB_MAXIMUM_THREADS",
  "NUMEXPR_NUM_THREADS",
)
# ==============================================================================
def _pin_worker_blas_threads():
  """
  ProcessPoolExecutor(initializer=...) hook: runs once at the start of
  every worker process, before any task is submitted to it.

  Belt-and-suspenders alongside process_image_worker's
  threadpool_limits(1): threadpoolctl patches BLAS thread counts at
  runtime regardless of when the library was loaded, which covers the
  default 'fork' start method (workers inherit an already-imported
  numpy/scipy). These env vars additionally cover libraries that read
  their thread count from the environment at import time (e.g. numexpr)
  and the 'spawn'/'forkserver' start methods, where each worker
  re-imports numpy/scipy fresh and would otherwise re-derive a
  per-process thread pool sized to all visible cores.
  """
  for var in BLAS_THREAD_ENV_VARS:
    environ[ var ] = "1"
# ==============================================================================
def process_images_parallel(
    image_list_,
    params_,
    output_path_,
    progress_callback_ = None,
    percent_threads_ = DEFAULT_PERCENT_THREADS,
    should_abort_ = None,
  ):
  """
  Run auto_roi over image_list_ using a process pool, reporting progress
  through progress_callback_ after each image completes.

  Shared orchestration used by the desktop GUI (lib/gui/processing_signal.py),
  the Streamlit webfront (lib/webapp/processing.py) and the headless batch
  CLI (run_batch.py), so all three frontends run identical computation.

  Args:
    image_list_ (list[str]): input image file paths
    params_ (dict): processing parameters (must be picklable)
    output_path_ (str): output directory path
    progress_callback_ (callable, optional): called as
      progress_callback_(completed_count, image_file, status, error_msg)
      after each image finishes. status is "success" or "error".
    percent_threads_ (float): fraction of CPU cores to use as workers
    should_abort_ (callable, optional): polled between completions; if it
      returns True, remaining futures are cancelled and processing stops.

  Returns:
    dict: {"processed": int, "errors": list[tuple[str, str]], "aborted": bool}
  """
  num_workers = max( 1, int( mp.cpu_count() * percent_threads_ ) )

  completed_count = 0
  errors = []
  aborted = False

  with ProcessPoolExecutor(
    max_workers = num_workers,
    initializer = _pin_worker_blas_threads,
  ) as executor:

    future_to_file = {
      executor.submit(
        process_image_worker,
        img_file,
        params_,
        output_path_
      ): img_file
      for img_file in image_list_
    }

    for future in as_completed( future_to_file ):

      if should_abort_ is not None and should_abort_():
        executor.shutdown( wait=False, cancel_futures=True )
        aborted = True
        break

      try:
        status, image_file, error_msg = future.result()

        if status == "error":
          errors.append( ( image_file, error_msg ) )

      except Exception as e:
        image_file = future_to_file[ future ]
        status = "error"
        error_msg = f"Worker crash: {type( e ).__name__}: {str( e )}"
        errors.append( ( image_file, error_msg ) )

      completed_count += 1

      if progress_callback_ is not None:
        progress_callback_( completed_count, image_file, status, error_msg )

  return {
    "processed": completed_count,
    "errors": errors,
    "aborted": aborted,
  }
