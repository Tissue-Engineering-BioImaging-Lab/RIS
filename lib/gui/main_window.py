
from os import (
  listdir,
  path,
)
from os.path import (
  join,
  abspath,
  dirname,
)
from lib.gui import (
  processing_signal,
  constants,
  styles,
  widgets,
  dialogs,
)
from lib.log import (
  Logger,
)
from PyQt6.QtGui import QPixmap, QImageReader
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
version = 10
patched = 0
released = 1

# ==============================================================================
TEB_URL = "https://www.teb-lab.com/"
TEB_GITHUB_URL = 'https://github.com/Tissue-Engineering-BioImaging-Lab/auto_roi_analysis/discussions'

# ==============================================================================
SCRIPT_DIR = dirname( abspath(__file__) )
TEB_LOGO_LABEL = join(SCRIPT_DIR, '../../docs/art/label/teb_label_auto-roi-saris.png')

# ==============================================================================
from datetime import datetime
__author__    = f"Guilherme Contesini dos Santos"
__copyright__ = f"Copyright (c) 2025 {__author__}"
__license__   = f"GLPv3"
__version__   = f"{released}.{patched}.{version}"
__email__     = f"gcontesini@gmail.com"
__status__    = f"under development"
__date__      = f"{datetime.now().strftime('%Y-%m-%d_%H-%M-%S_')}"

# ==============================================================================
class Auto_ROI_GUI_Window( QMainWindow ):

  def __init__( self ):
    self.log = Logger.get_logger( )
    self.log.debug( "GUI: gui constructor" )
    super().__init__()

    self.input_folder_path = None
    self.output_folder_path = None
    self.imaging_mode = constants.Image_Modes.FLUORESCENT.value
    self.init_ui()
    self.log.debug( "GUI: gui constructor finished" )

# ==============================================================================
  def init_ui( self ):
    self.log.debug( "GUI: Initializing main window " )
    self.setWindowTitle( constants.UI_Constants.WINDOW_TITLE )
    self.setMinimumSize(
      constants.UI_Constants.WINDOW_MIN_WIDTH,
      constants.UI_Constants.WINDOW_MIN_HEIGHT
    )

    central_widget = QWidget()
    self.setCentralWidget( central_widget )

    main_layout = QVBoxLayout()
    main_layout.setSpacing( constants.UI_Constants.LAYOUT_SPACING )
    central_widget.setLayout( main_layout )

    self.create_logo_section( main_layout )
    self.create_file_selection_section( main_layout )
    self.create_parameters_section( main_layout )

    main_layout.addStretch()

    self.create_bottom_buttons_section( main_layout )
    self.log.debug( "GUI: Main window set up" )
# ==============================================================================
  def create_logo_section(self, parent_layout_):

    self.log.debug("GUI: Creating logo section")
    logo_label = QLabel()
    logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    logo_label.setFixedHeight(constants.UI_Constants.LOGO_HEIGHT)

    logo_path = TEB_LOGO_LABEL
    abs_path = path.abspath(logo_path)
    self.log.debug(f"GUI: Attempting to load logo from: {abs_path}")
    self.log.debug(f"GUI: File exists: {path.exists(abs_path)}")

    supported_formats = [fmt.data().decode() for fmt in QImageReader.supportedImageFormats()]
    self.log.debug(f"GUI: Supported image formats: {supported_formats}")
    
    if not path.exists(abs_path):
      self.log.error(f"GUI: Logo file not found at {abs_path}")
      logo_label.setText("TEB Auto-ROI")
      logo_label.setStyleSheet(styles.Style_Sheets.LOGO)
      parent_layout_.addWidget(logo_label)
      return

    pixmap = QPixmap(abs_path)

    if pixmap.isNull():
      self.log.error(f"GUI: Failed to load logo image from {abs_path}")
      self.log.error(f"GUI: File size: {path.getsize(abs_path)} bytes")

      reader = QImageReader(abs_path)
      if not reader.canRead():
        self.log.error(f"GUI: QImageReader error: {reader.errorString()}")

      logo_label.setText("TEB Auto-ROI")

    else:
      self.log.debug(f"GUI: Logo loaded successfully. Size: {pixmap.width()}x{pixmap.height()}")
      scaled_pixmap = pixmap.scaledToHeight(
        constants.UI_Constants.LOGO_HEIGHT,
        Qt.TransformationMode.SmoothTransformation
      )
      logo_label.setPixmap(scaled_pixmap)

    logo_label.setStyleSheet(styles.Style_Sheets.LOGO)
    parent_layout_.addWidget(logo_label)
    self.log.debug("GUI: Logo section created")

# ==============================================================================
  def create_file_selection_section( self, parent_layout_ ):
    self.log.debug( "GUI: Creating file selection section " )
    file_group = QGroupBox( "File Selection" )
    file_layout = QVBoxLayout()
    file_group.setLayout( file_layout )

    self.input_widget = widgets.File_Selection_Widget( "Select Input Folder" )
    self.input_widget.get_button().clicked.connect( self.select_input_folder )
    file_layout.addWidget( self.input_widget )

    self.output_widget = widgets.File_Selection_Widget( "Select Output Folder" )
    self.output_widget.get_button().clicked.connect( self.select_output_folder )
    file_layout.addWidget( self.output_widget )

    parent_layout_.addWidget( file_group )
    self.log.debug( "GUI: File selection section created" )

# ==============================================================================
  def create_parameters_section( self, parent_layout_ ):
    self.log.debug( "GUI: Creating parameters section " )
    self.params_widget = widgets.Parameters_Widget()
    self.params_widget.imaging_mode_widget.mode_changed.connect( self.set_imaging_mode )
    parent_layout_.addWidget( self.params_widget )
    self.log.debug( "GUI: Parameters section created" )

# ==============================================================================
  def create_bottom_buttons_section( self, parent_layout_ ):
    self.log.debug( "GUI: Creating bottom buttons " )
    bottom_layout = QHBoxLayout()

    self.log.debug( "GUI: Creating left buttons " )
    left_buttons_layout = QHBoxLayout()
    left_buttons_layout.setSpacing( constants.UI_Constants.BUTTON_SPACING )

    contact_button = widgets.Icon_Button( "✉️", "Contact Us" )
    contact_button.clicked.connect( self.on_contact_us )

    bug_button = widgets.Icon_Button( "🐞", "Report Bug" )
    bug_button.clicked.connect( self.on_report_bug )

    info_button = widgets.Icon_Button( "🛈", "Information" )
    info_button.clicked.connect( self.on_show_info )

    left_buttons_layout.addWidget( contact_button )
    left_buttons_layout.addWidget( bug_button )
    left_buttons_layout.addWidget( info_button )
    left_buttons_layout.addStretch()
    self.log.debug( "GUI: Left buttons created" )

    self.log.debug( "GUI: Creating right buttons " )
    right_buttons_layout = QHBoxLayout()
    right_buttons_layout.setSpacing( constants.UI_Constants.BUTTON_SPACING )

    start_button = QPushButton( "Start" )
    start_button.clicked.connect( self.start_processing )
    start_button.setStyleSheet( styles.Style_Sheets.START_BUTTON )

    exit_button = QPushButton( "Exit" )
    
    exit_button.clicked.connect( self.close )
    exit_button.clicked.connect( self.close_software )
    exit_button.setStyleSheet( styles.Style_Sheets.EXIT_BUTTON )

    right_buttons_layout.addWidget( start_button )
    right_buttons_layout.addWidget( exit_button )
    self.log.debug( "GUI: Right buttons created" )

    bottom_layout.addLayout( left_buttons_layout )
    bottom_layout.addLayout( right_buttons_layout )

    parent_layout_.addLayout( bottom_layout )
    self.log.debug( "GUI: Bottom buttons created" )

# ==============================================================================
  def select_input_folder( self ):
    input_folder_path = dialogs.File_Dialog_Handler.select_input_folder( self )
    if input_folder_path:
      self.input_folder_path = input_folder_path
      self.input_widget.set_file_path( input_folder_path )
      self.log.info( f"USER: Input folder selected {input_folder_path}" )
    else: 
      self.log.info( "USER: No input folder selected" )

# ==============================================================================
  def select_output_folder( self ):
    output_folder_path = dialogs.File_Dialog_Handler.select_ouput_folder( self )
    if output_folder_path:
      self.output_folder_path = output_folder_path
      self.output_widget.set_file_path( output_folder_path )
      self.log.info( f"USER: Output folder selected {output_folder_path}" )
    else: 
      self.log.info( "USER: No output folder selected" )

# ==============================================================================
  def set_imaging_mode( self, mode_ ):
    self.log.info( f"USER: Imaging mode changed to {mode_}" )
    self.imaging_mode = mode_

# ==============================================================================
  def start_processing( self ):

    if not self.input_folder_path:
      self.log.info( "USER: No input folder selected" )
      self.on_generic_error( message_ = "Please select a input folder" )
      return

    if not self.output_folder_path:
      self.log.info( "USER: No output folder selected" )
      self.on_generic_error( message_ = "Please select a output folder" )
      return

    format_list = constants.File_Constants.VALID_IMAGE_FORMATS
    image_list_ = []

    try:
      self.log.info( 
        f'''
        USER: Processing start:
        Input folder: {self.input_folder_path},
        Output folder: {self.output_folder_path}
        Parameters: {self.params_widget.get_parameters()}
        '''
      )
      Logger.flush_all()
      list_files = listdir( self.input_folder_path )
      image_list_ = [
        join(self.input_folder_path, file) for file in list_files if file.split('.')[-1].lower() in format_list
      ]

    except Exception as e:
      self.log.error( f"Error: {e}.No valid images found in {self.input_folder_path}!" )
      Logger.flush_all()
      self.on_generic_error( message_ =f"Error: {e}.No valid images found in {self.input_folder_path}!" )
      return

    if len(image_list_) == 0:
      self.log.info( "USER: No valid images found" )
      self.on_generic_error( message_ =f"No valid images found in {self.input_folder_path}!" )
      Logger.flush_all()
      return

    params = self.params_widget.get_parameters( )

    self.progress_dialog = dialogs.Progress_Dialog( len(image_list_), self )
    self.progress_dialog.show()

    self.processing_thread = processing_signal.Processing_Signal(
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
    '''Handle progress updates from processing thread'''
    if hasattr(self, 'progress_dialog') and self.progress_dialog:
      self.progress_dialog.update_progress( current_, filename_ )

# ==============================================================================
  def on_generic_error( self, message_ ):
    msg_box = QMessageBox( self )
    msg_box.setIcon( QMessageBox.Icon.Warning )
    msg_box.setText( f"{message_}" )
    msg_box.setWindowTitle( "Alert" )
    msg_box.setStandardButtons( QMessageBox.StandardButton.Ok )
    msg_box.exec()

# ==============================================================================
  def on_image_error(self, filename, error_msg):
    '''Handle image errors in the main thread'''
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
  def on_contact_us( self ):
    self.log.info( "USER: Contact us" )
    msg_box = QMessageBox(self)
    msg_box.setIcon(QMessageBox.Icon.Information)
    msg_box.setWindowTitle("Contact Us")
    msg_box.setText(
      f'''
      You are always welcome, and encourage to reach out to us via our website\n
      {TEB_URL}
      '''
    )
    msg_box.setStandardButtons(QMessageBox.StandardButton.Ok)
    msg_box.exec()

# ==============================================================================
  def on_report_bug( self ):
    self.log.info( "USER: Report bug" )
    msg_box = QMessageBox( self )
    msg_box.setIcon( QMessageBox.Icon.Information )
    msg_box.setWindowTitle( "Report Bug" )
    msg_box.setText(
      f'''
      TEB Auto-RoI software: { __version__ }
      To report bug please visit our github discussion page\n
      {TEB_GITHUB_URL}
      '''
    )
    msg_box.setStandardButtons(QMessageBox.StandardButton.Ok)
    msg_box.exec()

# ==============================================================================
  def on_show_info( self ):
    self.log.info( "USER: Show info" )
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
  def close_software( self ):
    self.log.info( "USER: Closing software" )
    Logger.flush_all()
    self.close( )
    return