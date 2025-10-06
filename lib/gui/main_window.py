
from PyQt6.QtWidgets import (
  QMainWindow,
  QWidget,
  QVBoxLayout,
  QHBoxLayout,
  QPushButton,
  QLabel
)
from PyQt6.QtCore import Qt

import lib.gui as gui

# ==============================================================================
class AutoROIWindow( QMainWindow ):

  def __init__( self ):
    super().__init__()

    self.input_image_path = None
    self.output_folder_path = None

    self.init_ui()

  def init_ui( self ):
    self.setWindowTitle( gui.constants.UIConstants.WINDOW_TITLE )
    self.setMinimumSize(
      gui.constants.UIConstants.WINDOW_MIN_WIDTH,
      gui.constants.UIConstants.WINDOW_MIN_HEIGHT
    )

    central_widget = QWidget()
    self.setCentralWidget( central_widget )

    main_layout = QVBoxLayout()
    main_layout.setSpacing( gui.constants.UIConstants.LAYOUT_SPACING )
    central_widget.setLayout( main_layout )

    self.create_logo_section( main_layout )
    self.create_file_selection_section( main_layout )
    self.create_parameters_section( main_layout )

    main_layout.addStretch()

    self.create_bottom_buttons_section( main_layout )

  def create_logo_section( self, parent_layout_ ):
    logo_label = QLabel()
    logo_label.setAlignment( Qt.AlignmentFlag.AlignCenter )
    logo_label.setFixedHeight( gui.constants.UIConstants.LOGO_HEIGHT )
    logo_label.setText( "AUTO-ROI" )
    logo_label.setStyleSheet( gui.styles.StyleSheets.LOGO )

    parent_layout_.addWidget( logo_label )

  def create_file_selection_section( self, parent_layout_ ):
    from PyQt6.QtWidgets import QGroupBox

    file_group = QGroupBox( "File Selection" )
    file_layout = QVBoxLayout()
    file_group.setLayout( file_layout )

    self.input_widget = gui.widgets.FileSelectionWidget( "Select Input Image" )
    self.input_widget.get_button().clicked.connect( self.select_input_image )
    file_layout.addWidget( self.input_widget )

    self.output_widget = gui.widgets.FileSelectionWidget( "Select Output Folder" )
    self.output_widget.get_button().clicked.connect( self.select_output_folder )
    file_layout.addWidget( self.output_widget )

    parent_layout_.addWidget( file_group )

  def create_parameters_section( self, parent_layout_ ):
    self.params_widget = gui.widgets.ParametersWidget()
    parent_layout_.addWidget( self.params_widget )

  def create_bottom_buttons_section( self, parent_layout_ ):
    bottom_layout = QHBoxLayout()

    left_buttons_layout = QHBoxLayout()
    left_buttons_layout.setSpacing( gui.constants.UIConstants.BUTTON_SPACING )

    contact_button = gui.widgets.IconButton( "📧", "Contact Us" )
    contact_button.clicked.connect( self.contact_us )

    bug_button = gui.widgets.IconButton( "🐛", "Report Bug" )
    bug_button.clicked.connect( self.report_bug )

    info_button = gui.widgets.IconButton( "ℹ️", "Information" )
    info_button.clicked.connect( self.show_info )

    left_buttons_layout.addWidget( contact_button )
    left_buttons_layout.addWidget( bug_button )
    left_buttons_layout.addWidget( info_button )
    left_buttons_layout.addStretch()

    right_buttons_layout = QHBoxLayout()
    right_buttons_layout.setSpacing( gui.constants.UIConstants.BUTTON_SPACING )

    start_button = QPushButton( "Start" )
    start_button.clicked.connect( self.start_processing )
    start_button.setStyleSheet( gui.styles.StyleSheets.START_BUTTON )

    exit_button = QPushButton( "Exit" )
    exit_button.clicked.connect( self.close )
    exit_button.setStyleSheet( gui.styles.StyleSheets.EXIT_BUTTON )

    right_buttons_layout.addWidget( start_button )
    right_buttons_layout.addWidget( exit_button )

    bottom_layout.addLayout( left_buttons_layout )
    bottom_layout.addLayout( right_buttons_layout )

    parent_layout_.addLayout( bottom_layout )

  def select_input_image( self ):
    file_path = gui.dialogs.FileDialogHandler.select_image( self )

    if file_path:
      self.input_image_path = file_path
      self.input_widget.set_file_path( file_path )

  def select_output_folder( self ):
    folder_path = gui.dialogs.FileDialogHandler.select_folder( self )

    if folder_path:
      self.output_folder_path = folder_path
      self.output_widget.set_file_path( folder_path )

  def start_processing( self ):
    if not self.input_image_path or not self.output_folder_path:
      print( "Please select both input image and output folder" )
      return

    params = self.params_widget.get_parameters()
    print( f"Starting processing with parameters: {params}" )
    print( f"Input: {self.input_image_path}" )
    print( f"Output: {self.output_folder_path}" )
    # ! Call AUTO from the backend
    
  def contact_us( self ):
    # todo : add contact us window
    print( "Contact Us clicked" )
  def report_bug( self ):
    # todo : add report bug window
    print( "Report Bug clicked" )

  def show_info( self ):
    # todo : add Show info window
    print( "Information clicked" )

