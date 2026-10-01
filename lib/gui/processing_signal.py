from lib.processing import process_images_parallel
from PyQt6.QtCore import QThread, pyqtSignal
import multiprocessing as mp

PERCENT_THREADS = 0.75
# ==============================================================================
# == Qt Thread with Parallel Processing
# ==============================================================================
class Processing_Signal( QThread ):
  """
  QThread for parallel image processing.

  Delegates pool orchestration to lib.processing.process_images_parallel
  (shared with the webfront and headless batch CLI) while re-emitting its
  progress as Qt signals from the main thread. Uses 75% of available
  cores to prevent system overload.
  """

  finished = pyqtSignal()
  error = pyqtSignal( str )
  progress = pyqtSignal( int, str )
  aborted = pyqtSignal( int )
  image_error = pyqtSignal( str, str )

  # ==========================================================================
  def __init__(
    self,
    image_list_,
    params_,
    output_path_
  ):
    """
    Initialize parallel processing thread.

    Args:
      image_list_ (List[str]): Input image file paths
      params_ (dict): Processing parameters (must be picklable)
      output_path_ (str): Output directory path

    Note:
      Calculates optimal worker count as 75% of CPU cores.
    """
    super().__init__()

    self.image_list = [
      file for file in image_list_
      if file.lower().endswith(('.tif', '.tiff', '.png', '.jpg', '.jpeg'))
    ]
    self.params = params_
    self.output_path = output_path_
    self._abort_requested = False

    self.num_workers = max(
      1,
      int( mp.cpu_count() * PERCENT_THREADS )
    )

  # ==========================================================================
  def abort( self ):
    """
    Request graceful abortion of processing pipeline.

    Sets flag checked by main processing loop. Pending futures
    will be cancelled via executor.shutdown(cancel_futures=True).

    Thread Safety:
      Safe to call from any thread (flag is atomic operation).
    """
    self._abort_requested = True

  # ==========================================================================
  def run( self ):
    """
    Execute parallel image processing with Qt signal coordination.

    Architecture:
      1. Delegate to lib.processing.process_images_parallel
      2. Re-emit its per-image progress as Qt signals
      3. Handle abort requests via the should_abort_ callback

    Error Handling:
      - Individual image errors: Emit image_error, continue processing
      - Pipeline failures: Emit error signal, abort processing

    Performance:
      ~6x speedup on 8-core systems vs sequential processing.
    """

    try:
      result = process_images_parallel(
        self.image_list,
        self.params,
        self.output_path,
        progress_callback_ = self._emit_progress,
        percent_threads_ = PERCENT_THREADS,
        should_abort_ = lambda: self._abort_requested,
      )

      if result[ "aborted" ]:
        self.aborted.emit( result[ "processed" ] )
        return

      self.finished.emit()

    except Exception as e:
      # Catastrophic pipeline failure (executor creation, etc)
      self.error.emit(
        f"Pipeline initialization failed: "
        f"{type( e ).__name__}: {str( e )}"
      )

  # ==========================================================================
  def _emit_progress( self, completed_count_, image_file_, status_, error_msg_ ):
    """Translate a process_images_parallel progress tick into Qt signals."""
    if status_ == "error":
      self.image_error.emit( image_file_, error_msg_ )

    self.progress.emit( completed_count_, image_file_ )
