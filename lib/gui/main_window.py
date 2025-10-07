
from PyQt6.QtWidgets import (
  QMainWindow,
  QWidget,
  QVBoxLayout,
  QHBoxLayout,
  QPushButton,
  QMessageBox,
  QLabel
)
from PyQt6.QtCore import Qt

import lib as lib
# ==============================================================================
class AutoROIWindow( QMainWindow ):

  def __init__( self ):
    super().__init__()

    self.input_image_path = None
    self.output_folder_path = None

    self.init_ui()

  def init_ui( self ):
    self.setWindowTitle( lib.gui.constants.UIConstants.WINDOW_TITLE )
    self.setMinimumSize(
      lib.gui.constants.UIConstants.WINDOW_MIN_WIDTH,
      lib.gui.constants.UIConstants.WINDOW_MIN_HEIGHT
    )

    central_widget = QWidget()
    self.setCentralWidget( central_widget )

    main_layout = QVBoxLayout()
    main_layout.setSpacing( lib.gui.constants.UIConstants.LAYOUT_SPACING )
    central_widget.setLayout( main_layout )

    self.create_logo_section( main_layout )
    self.create_file_selection_section( main_layout )
    self.create_parameters_section( main_layout )

    main_layout.addStretch()

    self.create_bottom_buttons_section( main_layout )

  def create_logo_section( self, parent_layout_ ):
    logo_label = QLabel()
    logo_label.setAlignment( Qt.AlignmentFlag.AlignCenter )
    logo_label.setFixedHeight( lib.gui.constants.UIConstants.LOGO_HEIGHT )
    logo_label.setText( "AUTO-ROI" )
    logo_label.setStyleSheet( lib.gui.styles.StyleSheets.LOGO )

    parent_layout_.addWidget( logo_label )

  def create_file_selection_section( self, parent_layout_ ):
    from PyQt6.QtWidgets import QGroupBox

    file_group = QGroupBox( "File Selection" )
    file_layout = QVBoxLayout()
    file_group.setLayout( file_layout )

    self.input_widget = lib.gui.widgets.FileSelectionWidget( "Select Input Image" )
    self.input_widget.get_button().clicked.connect( self.select_input_image )
    # self.input_widget.get_button().clicked.connect( self.select_input_folder )
    file_layout.addWidget( self.input_widget )

    self.output_widget = lib.gui.widgets.FileSelectionWidget( "Select Output Folder" )
    self.output_widget.get_button().clicked.connect( self.select_output_folder )
    file_layout.addWidget( self.output_widget )

    parent_layout_.addWidget( file_group )

  def create_parameters_section( self, parent_layout_ ):
    self.params_widget = lib.gui.widgets.ParametersWidget()
    parent_layout_.addWidget( self.params_widget )

  def create_bottom_buttons_section( self, parent_layout_ ):
    bottom_layout = QHBoxLayout()

    left_buttons_layout = QHBoxLayout()
    left_buttons_layout.setSpacing( lib.gui.constants.UIConstants.BUTTON_SPACING )

    contact_button = lib.gui.widgets.IconButton( "✉️", "Contact Us" )
    contact_button.clicked.connect( self.contact_us )

    bug_button = lib.gui.widgets.IconButton( "🐞", "Report Bug" )
    bug_button.clicked.connect( self.report_bug )

    info_button = lib.gui.widgets.IconButton( "🛈", "Information" )
    info_button.clicked.connect( self.show_info )

    left_buttons_layout.addWidget( contact_button )
    left_buttons_layout.addWidget( bug_button )
    left_buttons_layout.addWidget( info_button )
    left_buttons_layout.addStretch()

    right_buttons_layout = QHBoxLayout()
    right_buttons_layout.setSpacing( lib.gui.constants.UIConstants.BUTTON_SPACING )

    start_button = QPushButton( "Start" )
    start_button.clicked.connect( self.start_processing )
    start_button.setStyleSheet( lib.gui.styles.StyleSheets.START_BUTTON )

    exit_button = QPushButton( "Exit" )
    exit_button.clicked.connect( self.close )
    exit_button.setStyleSheet( lib.gui.styles.StyleSheets.EXIT_BUTTON )

    right_buttons_layout.addWidget( start_button )
    right_buttons_layout.addWidget( exit_button )

    bottom_layout.addLayout( left_buttons_layout )
    bottom_layout.addLayout( right_buttons_layout )

    parent_layout_.addLayout( bottom_layout )

  def select_input_image( self ):
    file_path = lib.gui.dialogs.FileDialogHandler.select_image( self )
    
    if file_path:
      self.input_image_path = file_path
      self.input_widget.set_file_path( file_path )
    
    # ! in case we use input folder of images
    # def select_input_folder( self )
    # input_folder_path = lib.gui.dialogs.FileDialogHandler.select_input_folder( self )
    # if input_folder_path:
    #   self.input_folder_path = input_folder_path
    #   self.input_widget.set_file_path( input_folder_path )
    
  def select_output_folder( self ):
    output_folder_path = lib.gui.dialogs.FileDialogHandler.select_ouput_folder( self )

    if output_folder_path:
      self.output_folder_path = output_folder_path
      self.output_widget.set_file_path( output_folder_path )
# ==============================================================================
  def start_processing( self ):
    if not self.input_image_path or not self.output_folder_path:
      msg_box = QMessageBox( self )
      msg_box.setIcon( QMessageBox.Icon.Warning )
      msg_box.setText( "Please select both input image and output folder" )
      msg_box.setWindowTitle( "Missing Selection" )
      msg_box.setStandardButtons( QMessageBox.StandardButton.Ok )
      msg_box.exec()
      return
    
    params = self.params_widget.get_parameters( )
    
    self.processing_dialog = QMessageBox( )
    self.processing_dialog.setText( "Processing image, please wait..." )
    self.processing_dialog.setWindowTitle( "Processing" )
    self.processing_dialog.setStandardButtons( QMessageBox.StandardButton.NoButton )
    self.processing_dialog.setModal( True )
    self.processing_dialog.show( )

    self.processing_thread = lib.gui.ProcessingThread(
      self.input_image_path, 
      params, 
      self.output_folder_path
    )
    
    self.processing_thread.finished.connect( self.on_processing_finished )
    self.processing_thread.error.connect( self.on_processing_error )
    self.processing_thread.start( )
  
# ==============================================================================
  def contact_us( self ):
    # todo : add contact us popups
    print( "Contact Us clicked" )
# ==============================================================================
  def report_bug( self ):
    # todo : add report bug popups
    print( "Report Bug clicked" )
# ==============================================================================
  def show_info( self ):
    # todo : add Show info popups
    print( "Information clicked" )
# ==============================================================================
  def on_processing_finished(self):
    
    if hasattr(self, 'processing_dialog') and self.processing_dialog:
      self.processing_dialog.close()
      self.processing_dialog.deleteLater()  # Ensure cleanup
    
    msg_box = QMessageBox(self)  # Add parent
    msg_box.setText("✔️ Image was processed")
    msg_box.setWindowTitle("Image Processing Complete")
    msg_box.setStandardButtons(QMessageBox.StandardButton.Ok)
    msg_box.exec()
# ==============================================================================
  def on_processing_error(self, error_msg):
    self.processing_dialog.close()
    
    msg_box = QMessageBox()
    msg_box.setIcon(QMessageBox.Icon.Critical)
    msg_box.setText(f"Error during processing: {error_msg}")
    msg_box.setWindowTitle("Processing Error")
    msg_box.setStandardButtons(QMessageBox.StandardButton.Ok)
    msg_box.exec()  