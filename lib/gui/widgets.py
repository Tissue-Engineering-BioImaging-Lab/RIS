
from pathlib import Path
from lib.gui import (
  styles,
  constants,
)
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
  QWidget,
  QVBoxLayout,
  QHBoxLayout,
  QPushButton,
  QRadioButton,
  QButtonGroup,
  QLabel,
  QComboBox,
  QDoubleSpinBox,
  QSpinBox,
  QGroupBox,
  QFormLayout
)
#===============================================================================
class File_Selection_Widget( QWidget ):
  # >> File section or Folder Selection
  file_selected = pyqtSignal( str )
  # ============================================================================
  def __init__( self, button_text_, parent_ = None ):
    super().__init__( parent_ )
    self.button_text = button_text_
    self.init_ui()
  # ============================================================================
  def init_ui( self ):
    layout = QHBoxLayout()
    layout.setContentsMargins( 0, 0, 0, 0 )
    self.setLayout( layout )

    self.button = QPushButton( self.button_text )
    self.label = QLabel( constants.File_Constants.NO_FILE_SELECTED )
    self.label.setStyleSheet( styles.Style_Sheets.FILE_LABEL_UNSELECTED )

    layout.addWidget( self.button )
    layout.addWidget( self.label, 1 )
  # ============================================================================
  def set_file_path( self, path_ ):
    
    self.label.setText( Path( path_ ).name )
    self.label.setStyleSheet( styles.Style_Sheets.FILE_LABEL_SELECTED )
    self.file_selected.emit( path_ )
  # ============================================================================
  def get_button( self ):
    return self.button
#===============================================================================
class Parameters_Widget( QWidget ):
  # >> Build the Parameter Widget as a single block Widget
  def __init__( self, parent_ = None ):
    super().__init__( parent_ )
    self.imaging_mode = "Brightfield"
    self.saris_mode = constants.Parameter_Constants.SARIS_MODE_DEFAULT
    self.init_ui()
  # ============================================================================
  def init_ui( self ):
    layout = QVBoxLayout()
    layout.setContentsMargins( 0, 0, 0, 0 )
    self.setLayout( layout )

    self.imaging_mode_widget = Imaging_Mode_Widget()
    self.imaging_mode_widget.mode_changed.connect( self.set_imaging_mode )
    layout.addWidget( self.imaging_mode_widget )

    self.saris_mode_widget = Saris_Mode_Widget()
    self.saris_mode_widget.mode_changed.connect( self.set_saris_mode )
    layout.addWidget( self.saris_mode_widget )

    params_group = QGroupBox( "Parameters" )
    params_layout = QFormLayout()
    params_group.setLayout( params_layout )

    self.criteria_combo = QComboBox()
    self.criteria_combo.addItems( constants.Parameter_Constants.CRITERIA_OPTIONS )
    params_layout.addRow( "Criteria:", self.criteria_combo )

    self.window_scale_spin = QDoubleSpinBox()
    self.window_scale_spin.setRange(
      constants.Parameter_Constants.WINDOW_SCALE_MIN,
      constants.Parameter_Constants.WINDOW_SCALE_MAX
    )
    self.window_scale_spin.setSingleStep( constants.Parameter_Constants.WINDOW_SCALE_STEP )
    self.window_scale_spin.setValue( constants.Parameter_Constants.WINDOW_SCALE_DEFAULT )
    self.window_scale_spin.setDecimals( constants.Parameter_Constants.WINDOW_SCALE_DECIMALS )
    params_layout.addRow( "Window Scale:", self.window_scale_spin )

    self.num_samples_spin = QSpinBox()
    self.num_samples_spin.setRange(
      constants.Parameter_Constants.NUM_SAMPLES_MIN,
      constants.Parameter_Constants.NUM_SAMPLES_MAX
    )
    self.num_samples_spin.setValue( constants.Parameter_Constants.NUM_SAMPLES_DEFAULT )
    params_layout.addRow( "Number Samples:", self.num_samples_spin )

    self.rank_combo = QComboBox()
    self.rank_combo.addItems( constants.Parameter_Constants.RANK_OPTIONS )
    params_layout.addRow( "Rank:", self.rank_combo )

    layout.addWidget( params_group )
  # ============================================================================
  def set_imaging_mode( self, mode_ ):
    self.imaging_mode = mode_
  # ============================================================================
  def set_saris_mode( self, mode_ ):
    self.saris_mode = mode_
  # ===========================================================================
  def get_parameters( self ):
    return {
      'criteria': self.criteria_combo.currentText(),
      'window_scale': self.window_scale_spin.value(),
      'number_samples': self.num_samples_spin.value(),
      'rank': self.rank_combo.currentText(),
      'imaging_mode': self.imaging_mode,
      'saris_mode': self.saris_mode,
    }
#===============================================================================
class Icon_Button( QPushButton ):

  def __init__( self, icon_text_, tooltip_, parent_ = None ):
    super().__init__( icon_text_, parent_ )
    self.setToolTip( tooltip_ )
    self.setFixedSize(
      constants.UI_Constants.ICON_BUTTON_SIZE,
      constants.UI_Constants.ICON_BUTTON_SIZE
    )
#===============================================================================
class Imaging_Mode_Widget( QWidget ):

  mode_changed = pyqtSignal( str )

  def __init__( self, parent_ = None ):
    super().__init__( parent_ )
    self.init_ui()
  # ============================================================================
  # >> Select Circular Options
  def init_ui( self ):
    layout = QVBoxLayout()
    layout.setContentsMargins( 0, 0, 0, 0 )
    self.setLayout( layout )

    mode_group = QGroupBox( "Imaging Mode" )
    mode_layout = QVBoxLayout()
    mode_group.setLayout( mode_layout )


    self.button_group = QButtonGroup( self )

    self.fluorescent_radio = QRadioButton( "Fluorescent" )
    self.brightfield_radio = QRadioButton( "Brightfield" )
    self.darkfield_radio = QRadioButton( "Darkfield" )

    self.button_group.addButton( self.brightfield_radio )
    self.button_group.addButton( self.darkfield_radio )
    self.button_group.addButton( self.fluorescent_radio )

    self.fluorescent_radio.setChecked( True )

    mode_layout.addWidget( self.brightfield_radio )
    mode_layout.addWidget( self.darkfield_radio )
    mode_layout.addWidget( self.fluorescent_radio )

    layout.addWidget( mode_group )

    self.brightfield_radio.toggled.connect( self.on_mode_changed )
    self.darkfield_radio.toggled.connect( self.on_mode_changed )
    self.fluorescent_radio.toggled.connect( self.on_mode_changed )
  # ============================================================================
  def on_mode_changed( self ):
    
    if self.brightfield_radio.isChecked():
      self.mode_changed.emit( "Brightfield" )

    elif self.darkfield_radio.isChecked():
      self.mode_changed.emit( "Darkfield" )

    elif self.fluorescent_radio.isChecked():
      self.mode_changed.emit( "Fluorescent" )
  # ============================================================================
  def get_selected_mode( self ):

    if self.brightfield_radio.isChecked():
      return "Brightfield"

    elif self.darkfield_radio.isChecked():
      return "Darkfield"

    elif self.fluorescent_radio.isChecked():
      return "Fluorescent"

    return None
# ==============================================================================
class Saris_Mode_Widget( QWidget ):
  # >> Select between the sliding-window (classic) and segmentation-guided
  # >> (AI) ROI-selection engines, as a circular-options group just like
  # >> Imaging_Mode_Widget.
  mode_changed = pyqtSignal( str )

  def __init__( self, parent_ = None ):
    super().__init__( parent_ )
    self.init_ui()
  # ============================================================================
  def init_ui( self ):
    layout = QVBoxLayout()
    layout.setContentsMargins( 0, 0, 0, 0 )
    self.setLayout( layout )

    mode_group = QGroupBox( "SARIS Mode" )
    mode_layout = QVBoxLayout()
    mode_group.setLayout( mode_layout )

    self.button_group = QButtonGroup( self )

    self.classic_radio = QRadioButton( "SARIS-classic" )
    self.ai_mode_radio = QRadioButton( "SARIS-AI-mode" )

    self.button_group.addButton( self.classic_radio )
    self.button_group.addButton( self.ai_mode_radio )

    self.classic_radio.setChecked( True )

    mode_layout.addWidget( self.classic_radio )
    mode_layout.addWidget( self.ai_mode_radio )

    layout.addWidget( mode_group )

    self.classic_radio.toggled.connect( self.on_mode_changed )
    self.ai_mode_radio.toggled.connect( self.on_mode_changed )
  # ============================================================================
  def on_mode_changed( self ):

    if self.classic_radio.isChecked():
      self.mode_changed.emit( constants.Parameter_Constants.SARIS_MODE_CLASSIC )

    elif self.ai_mode_radio.isChecked():
      self.mode_changed.emit( constants.Parameter_Constants.SARIS_MODE_AI )
  # ============================================================================
  def get_selected_mode( self ):

    if self.classic_radio.isChecked():
      return constants.Parameter_Constants.SARIS_MODE_CLASSIC

    elif self.ai_mode_radio.isChecked():
      return constants.Parameter_Constants.SARIS_MODE_AI

    return None
# ==============================================================================