import lib as lib
from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtWidgets import QMessageBox

# ============================================================================
class ProcessingSignal(QThread):
	finished = pyqtSignal()
	error = pyqtSignal(str)
	progress = pyqtSignal(int, str)
	aborted = pyqtSignal(int)
	image_error = pyqtSignal(str, str)
	
	# ============================================================================
	def __init__(self, image_list_, params_, output_path_):
		super().__init__()
		self.image_list = image_list_
		self.params = params_
		self.output_path = output_path_
		self._abort_requested = False
		
	# ============================================================================
	def abort(self):
		"""Request abortion of processing"""
		self._abort_requested = True

	# ============================================================================
	def run(self):
		try:
			for index, image_file in enumerate(self.image_list, 1):
				if self._abort_requested:
					self.aborted.emit(index - 1)
					return

				try:
					lib.auto_roi.auto_roi(image_file, self.params, self.output_path)

				except Exception as e:
					self.image_error.emit(image_file, str(e))
					return

				finally:
					self.progress.emit(index, image_file)

			self.finished.emit()

		except Exception as e:
			self.error.emit(str(e))