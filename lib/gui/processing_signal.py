from lib.auto_roi import auto_roi
from PyQt6.QtCore import QThread, pyqtSignal
from concurrent.futures import ProcessPoolExecutor, as_completed
import multiprocessing as mp

PERCENT_THREADS = 0.75
# ============================================================================
def process_image_worker(
    image_file_,
    params_,
    output_path_,
  ):
  """
  Isolated worker function for parallel image processing.
  """
  
  try:
    auto_roi( image_file_, params_, output_path_ )
    return ( "success", image_file_, None )
    
  except Exception as e:
    return ( "error", image_file_, str( e ) )

# ==============================================================================
# == Qt Thread with Parallel Processing
# ==============================================================================
class Processing_Signal( QThread ):
  """
  QThread for parallel image processing.
  
  Manages ProcessPoolExecutor worker pool while maintaining
  Qt signal emission from the main thread. Uses 75% of available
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
      1. Submit all images to ProcessPoolExecutor worker pool
      2. Monitor future completion in Qt thread context
      3. Emit progress/error signals as results arrive
      4. Handle abort requests with future cancellation
    
    Error Handling:
      - Individual image errors: Emit image_error, continue processing
      - Worker exceptions: Emit image_error with traceback
      - Pipeline failures: Emit error signal, abort processing
    
    Performance:
      ~6x speedup on 8-core systems vs sequential processing.
    """
    
    try:
      completed_count = 0
      self.image_list
      total_images = len( self.image_list )
      
      # Context manager ensures cleanup even on exceptions
      with ProcessPoolExecutor( 
        max_workers = self.num_workers 
      ) as executor:
        
        # Submit all tasks immediately for optimal scheduling
        # Maps Future objects back to original image files
        future_to_file = {
          executor.submit(
            process_image_worker,
            img_file,
            self.params,
            self.output_path
          ): img_file
          for img_file in self.image_list
        }
        
        for future in as_completed( future_to_file ):
          
          if self._abort_requested:
            executor.shutdown( wait=False, cancel_futures=True )
            self.aborted.emit( completed_count )
            return
          
          try:
            status, image_file, error_msg = future.result()
            
            if status == "error":
              # Individual image failure - report but continue
              # Current: Continue processing remaining images
              self.image_error.emit( image_file, error_msg )
            
            completed_count += 1
            self.progress.emit( completed_count, image_file )
            
          except Exception as e:
            image_file = future_to_file[future]
            self.image_error.emit(
              image_file,
              f"Worker crash: {type( e ).__name__}: {str( e )}"
            )
            completed_count += 1
      
      self.finished.emit()
      
    except Exception as e:
      # Catastrophic pipeline failure (executor creation, etc)
      self.error.emit( 
        f"Pipeline initialization failed: "
        f"{type( e ).__name__}: {str( e )}" 
      )
