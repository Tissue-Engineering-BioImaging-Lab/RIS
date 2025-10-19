
import os as os 
import lib as lib

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
  QMainWindow,
  QWidget,
  QVBoxLayout,
  QHBoxLayout,
  QPushButton,
  QMessageBox,
  QGroupBox,
  QLabel,
)
# ==============================================================================
import argparse as arg
import logging as logging
parser = arg.ArgumentParser( description="Log Level" )
parser.add_argument(
  '--log',
  type = str,
  choices = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'],
  default = 'WARNING',
  help = "Set log level output to console"
)
args = parser.parse_args()
level_ = getattr( logging, args.log.upper(), logging.WARNING )
# ==============================================================================
lib.logger.LoggerFactory.configure( level_ = level_ )
log = lib.logger.LoggerFactory.get_logger( __name__ )
# ==============================================================================
import git as git
version = len( list( git.Repo(".").iter_commits( 'HEAD' ) ) )
released = 0
patched = 0
# ==============================================================================
import datetime as dt
__author__    = f"Guilherme Contesini dos Santos"
__copyright__ = f"Copyright (c) 2025 {__author__}"
__license__   = f"GLPv3"
__version__   = f"{released}.{patched}.{version}"
__email__     = f"gcontesini@gmail.com"
__status__    = f"under development"
__date__      = f"{dt.datetime.now().strftime('%Y-%m-%d_%H-%M-%S_')}"
# ==============================================================================
class Auto_ROI_Window( QMainWindow ):

  def __init__( self ):
    super().__init__()

    self.input_folder_path = None
    self.output_folder_path = None
    self.imaging_mode = "Fluorescent"
    self.init_ui()
# ==============================================================================
  def init_ui( self ):
    self.setWindowTitle( lib.gui.constants.UI_Constants.WINDOW_TITLE )
    self.setMinimumSize(
      lib.gui.constants.UI_Constants.WINDOW_MIN_WIDTH,
      lib.gui.constants.UI_Constants.WINDOW_MIN_HEIGHT
    )

    central_widget = QWidget()
    self.setCentralWidget( central_widget )

    main_layout = QVBoxLayout()
    main_layout.setSpacing( lib.gui.constants.UI_Constants.LAYOUT_SPACING )
    central_widget.setLayout( main_layout )

    self.create_logo_section( main_layout )
    self.create_file_selection_section( main_layout )
    self.create_parameters_section( main_layout )

    main_layout.addStretch()

    self.create_bottom_buttons_section( main_layout )
# ==============================================================================
  def create_logo_section( self, parent_layout_ ):
    logo_label = QLabel()
    logo_label.setAlignment( Qt.AlignmentFlag.AlignCenter )
    logo_label.setFixedHeight( lib.gui.constants.UI_Constants.LOGO_HEIGHT )
    logo_label.setText( "AUTO-ROI" )
    logo_label.setStyleSheet( lib.gui.styles.Style_Sheets.LOGO )

    parent_layout_.addWidget( logo_label )
# ==============================================================================
  def create_file_selection_section( self, parent_layout_ ):

    file_group = QGroupBox( "File Selection" )
    file_layout = QVBoxLayout()
    file_group.setLayout( file_layout )

    self.input_widget = lib.gui.widgets.File_Selection_Widget( "Select Input Folder" )
    self.input_widget.get_button().clicked.connect( self.select_input_folder )
    file_layout.addWidget( self.input_widget )

    self.output_widget = lib.gui.widgets.File_Selection_Widget( "Select Output Folder" )
    self.output_widget.get_button().clicked.connect( self.select_output_folder )
    file_layout.addWidget( self.output_widget )

    parent_layout_.addWidget( file_group )
# ==============================================================================
  def create_parameters_section( self, parent_layout_ ):
    self.params_widget = lib.gui.widgets.Parameters_Widget()
    self.params_widget.imaging_mode_widget.mode_changed.connect( self.set_imaging_mode )
    parent_layout_.addWidget( self.params_widget )
# ==============================================================================
  def create_bottom_buttons_section( self, parent_layout_ ):
    bottom_layout = QHBoxLayout()

    left_buttons_layout = QHBoxLayout()
    left_buttons_layout.setSpacing( lib.gui.constants.UI_Constants.BUTTON_SPACING )

    contact_button = lib.gui.widgets.Icon_Button( "✉️", "Contact Us" )
    contact_button.clicked.connect( self.contact_us )

    bug_button = lib.gui.widgets.Icon_Button( "🐞", "Report Bug" )
    bug_button.clicked.connect( self.report_bug )

    info_button = lib.gui.widgets.Icon_Button( "🛈", "Information" )
    info_button.clicked.connect( self.show_info )

    left_buttons_layout.addWidget( contact_button )
    left_buttons_layout.addWidget( bug_button )
    left_buttons_layout.addWidget( info_button )
    left_buttons_layout.addStretch()

    right_buttons_layout = QHBoxLayout()
    right_buttons_layout.setSpacing( lib.gui.constants.UI_Constants.BUTTON_SPACING )

    start_button = QPushButton( "Start" )
    start_button.clicked.connect( self.start_processing )
    start_button.setStyleSheet( lib.gui.styles.Style_Sheets.START_BUTTON )

    exit_button = QPushButton( "Exit" )
    exit_button.clicked.connect( self.close )
    exit_button.setStyleSheet( lib.gui.styles.Style_Sheets.EXIT_BUTTON )

    right_buttons_layout.addWidget( start_button )
    right_buttons_layout.addWidget( exit_button )

    bottom_layout.addLayout( left_buttons_layout )
    bottom_layout.addLayout( right_buttons_layout )

    parent_layout_.addLayout( bottom_layout )
# ==============================================================================
  def select_input_folder( self ):
    input_folder_path = lib.gui.dialogs.File_Dialog_Handler.select_input_folder( self )
    if input_folder_path:
      self.input_folder_path = input_folder_path
      self.input_widget.set_file_path( input_folder_path )
# ==============================================================================
  def select_output_folder( self ):
    output_folder_path = lib.gui.dialogs.File_Dialog_Handler.select_ouput_folder( self )

    if output_folder_path:
      self.output_folder_path = output_folder_path
      self.output_widget.set_file_path( output_folder_path )
# ==============================================================================
  def set_imaging_mode( self, mode_ ):
    self.imaging_mode = mode_
    print( f"Imaging mode changed to: {mode_}" )
# ==============================================================================
  def start_processing( self ):
    
    if not self.input_folder_path or not self.output_folder_path:
      msg_box = QMessageBox( self )
      msg_box.setIcon( QMessageBox.Icon.Warning )
      msg_box.setText( "Please select both input folder and output folder" )
      msg_box.setWindowTitle( "Missing Selection" )
      msg_box.setStandardButtons( QMessageBox.StandardButton.Ok )
      msg_box.exec()
      return
    
    format_list = lib.gui.constants.File_Constants.VALID_IMAGE_FORMATS
    image_list_ = []
    
    try:
      list_files = os.listdir( self.input_folder_path )
      image_list_ = [ os.path.join(self.input_folder_path, file) for file in list_files if file.split('.')[-1].lower() in format_list]
      
    except Exception as e:
      msg_box = QMessageBox( self )
      msg_box.setIcon( QMessageBox.Icon.Critical )
      msg_box.setText( f"Error: {e}.No valid images found in {self.input_folder_path}!" )
      msg_box.setWindowTitle( "Folder Error" )
      msg_box.setStandardButtons( QMessageBox.StandardButton.Ok )
      msg_box.exec()
      return
    
    if len(image_list_) == 0:
      msg_box = QMessageBox( self )
      msg_box.setIcon( QMessageBox.Icon.Warning )
      msg_box.setText( f"No valid images found in {self.input_folder_path}" )
      msg_box.setWindowTitle( "No Images Found" )
      msg_box.setStandardButtons( QMessageBox.StandardButton.Ok )
      msg_box.exec()
      return
    
    params = self.params_widget.get_parameters( )
    
    self.progress_dialog = lib.gui.Progress_Dialog( len(image_list_), self )
    self.progress_dialog.show()

    self.processing_thread = lib.gui.Processing_Signal(
      image_list_,
      params, 
      self.output_folder_path
    )

    self.processing_thread.finished.connect( self.on_processing_finished )
    self.processing_thread.error.connect( self.on_processing_error )
    self.processing_thread.progress.connect( self.on_processing_progress )
    self.processing_thread.aborted.connect( self.on_processing_aborted )
    self.processing_thread.image_error.connect(self.on_image_error)
    
    self.progress_dialog.abort_button.clicked.connect( self.processing_thread.abort )
    
    self.processing_thread.start( )
# ==============================================================================
  def on_processing_progress( self, current_, filename_ ):
    """Handle progress updates from processing thread"""
    if hasattr(self, 'progress_dialog') and self.progress_dialog:
      self.progress_dialog.update_progress( current_, filename_ )
# ==============================================================================
  def on_image_error(self, filename, error_msg):
    """Handle image errors in the main thread"""
    if hasattr(self, 'progress_dialog') and self.progress_dialog:
      self.progress_dialog.close()
      self.progress_dialog.deleteLater()

    msg_box = QMessageBox()
    msg_box.setIcon(QMessageBox.Icon.Warning)
    msg_box.setText(f"Unable to open image {filename}. Error: {error_msg}")
    msg_box.setWindowTitle("Image Error")
    msg_box.setStandardButtons(QMessageBox.StandardButton.Ok)
    msg_box.exec()
# ==============================================================================
  def contact_us( self ):
    msg_box = QMessageBox(self)
    msg_box.setIcon(QMessageBox.Icon.Information)
    msg_box.setWindowTitle("Contact Us")
    msg_box.setText(
      f'''
      You are always welcome, and encourage to reach out to us via our website\n
      https://www.teb-lab.com/
      '''
    )
    msg_box.setStandardButtons(QMessageBox.StandardButton.Ok)
    msg_box.exec()
# ==============================================================================
  def report_bug( self ):
    msg_box = QMessageBox( self )
    msg_box.setIcon( QMessageBox.Icon.Information )
    msg_box.setWindowTitle( "Report Bug" )
    msg_box.setText(
      f'''
      TEB Auto-RoI software: { __version__ }
      To report bug please visit our github discussion page\n
      https://github.com/Tissue-Engineering-BioImaging-Lab/auto_roi_analysis/discussions.
      '''
    )
    msg_box.setStandardButtons(QMessageBox.StandardButton.Ok)
    msg_box.exec()
# ==============================================================================
  def show_info( self ):
    msg_box = QMessageBox( self )
    msg_box.setIcon( QMessageBox.Icon.Information )
    msg_box.setWindowTitle( "Documentation" )
    msg_box.setText(
      f'''
      The documentation can be found\n
      <url-link-to-sphinx>
      '''
    )
    msg_box.setStandardButtons( QMessageBox.StandardButton.Ok )
    msg_box.exec()
# ==============================================================================
  def on_processing_finished( self ):
    
    if hasattr( self, 'progress_dialog' ) and self.progress_dialog:
      self.progress_dialog.close( )
      self.progress_dialog.deleteLater( )
    
    msg_box = QMessageBox( self )
    msg_box.setText( "Process Finished!" )
    msg_box.setWindowTitle( "Processing Complete" )
    msg_box.setStandardButtons( QMessageBox.StandardButton.Ok )
    msg_box.exec( )
# ==============================================================================
  def on_processing_error( self, error_msg_ ):
    
    if hasattr( self, 'progress_dialog' ) and self.progress_dialog:
      self.progress_dialog.close()
      self.progress_dialog.deleteLater()
      
    msg_box = QMessageBox( self )
    msg_box.setIcon( QMessageBox.Icon.Critical )
    msg_box.setText(
      f'''
      Error during processing: {error_msg_}
      '''
    )
    msg_box.setWindowTitle( "Processing Error" )
    msg_box.setStandardButtons( QMessageBox.StandardButton.Ok )
    msg_box.exec( )
# ==============================================================================
  def on_processing_aborted( self, images_processed_ ):
    
    if hasattr(self, 'progress_dialog') and self.progress_dialog:
      self.progress_dialog.close()
      self.progress_dialog.deleteLater()
      
    msg_box = QMessageBox( self )
    msg_box.setIcon( QMessageBox.Icon.Information )
    msg_box.setText(
      f'''
      Processing aborted by user.\n
      {images_processed_} images were processed successfully.
      '''
    )
    msg_box.setWindowTitle( "Processing Aborted" )
    msg_box.setStandardButtons( QMessageBox.StandardButton.Ok )
    msg_box.exec( )
# ==============================================================================