
import lib as lib
from PyQt6.QtCore import QThread, pyqtSignal

class ProcessingThread( QThread ):
  finished = pyqtSignal()
  error = pyqtSignal( str )
  
  def __init__(self, input_path_, params_, output_path_):
    super().__init__()
    self.input_path = input_path_
    self.params = params_
    self.output_path = output_path_
  
  def run(self):
    try:
      lib.auto_roi.auto_roi( self.input_path, self.params, self.output_path )
      self.finished.emit()
    except Exception as e:
      self.error.emit(str(e))