
from os.path import (
  basename,
)
from lib.gui import (
  styles,
)
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
  QVBoxLayout,
  QProgressBar,
  QDialog,
  QLabel,
  QPushButton,
  QWidget,
  QHBoxLayout,
  QFileDialog,
)
# ==============================================================================
class File_Dialog_Handler( QDialog ):
  
  # @staticmethod
  # def select_image( parent_ ):
  #   file_path, _ = QFileDialog.getOpenFileName(
  #     parent_,
  #     "Select Input Image",
  #     "",
  #     lib.gui.constants.FileConstants.IMAGE_FILTER
  #   )
  #   return file_path if file_path else None
# ==============================================================================
  @staticmethod
  def select_input_folder( self ):
    folder_path = QFileDialog.getExistingDirectory(
      self,
      "Select Input Folder",
      ""
    )
    return folder_path if folder_path else None
# ==============================================================================
  @staticmethod
  def select_ouput_folder( self ):
    folder_path = QFileDialog.getExistingDirectory(
      self,
      "Select Output Folder",
      ""
    )
    return folder_path if folder_path else None

# ==============================================================================
class Progress_Dialog( QDialog ):
  
  def __init__( self, total_images_, parent_ = None ):
    
    super().__init__( parent_ )
    self.setWindowTitle( "Processing Images" )
    self.setModal( True )
    self.setMinimumWidth( 400 )
    
    layout = QVBoxLayout()
    self.setLayout( layout )
    
    self.status_label = QLabel( "Initializing..." )
    self.status_label.setAlignment( Qt.AlignmentFlag.AlignCenter )
    layout.addWidget( self.status_label )

    self.progress_bar = QProgressBar()
    self.progress_bar.setMinimum( 0 )
    self.progress_bar.setMaximum( total_images_ )
    self.progress_bar.setValue( 0 )
    layout.addWidget( self.progress_bar )
    

    self.detail_label = QLabel( f"0 / {total_images_} images processed" )
    self.detail_label.setAlignment( Qt.AlignmentFlag.AlignCenter )
    layout.addWidget( self.detail_label )
    
    # Add abort button
    self.abort_button = QPushButton( "Cancel" )
    self.abort_button.setStyleSheet( styles.Style_Sheets.ABORT_BUTTON )
    self.abort_button.setFixedWidth( 150 )
    self.abort_button.clicked.connect( self.request_abort )
    layout.addWidget( self.abort_button )

    button_container = QWidget()
    button_layout = QHBoxLayout( button_container )
    button_layout.setContentsMargins( 0, 0, 0, 0 )
    button_layout.addStretch()
    button_layout.addWidget( self.abort_button )
    button_layout.addStretch()
    
    layout.addWidget( button_container )
    
    self.total_images = total_images_
    self.abort_requested = False
# ==============================================================================
  def update_progress( self, current_, filename_ = None ):
    """Update progress bar and labels"""
    self.progress_bar.setValue( current_ )
    self.detail_label.setText( f"{current_} / {self.total_images} images processed" )
    
    if filename_:
      filename = basename( filename_ ).split( "." )[0]
      self.status_label.setText( f"Processing: {filename}" )
    
    percentage = int( ( current_ / self.total_images ) * 100 )
    self.setWindowTitle( f"Processing Images - {percentage}%" )
# ==============================================================================
  def request_abort( self ):
    """Handle abort button click"""
    self.abort_requested = True
    self.abort_button.setEnabled( False )
    self.abort_button.setText( "Cancelling..." )
    self.status_label.setText( "Process cancelled !" )
