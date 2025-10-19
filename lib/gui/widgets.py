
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
from PyQt6.QtCore import pyqtSignal
import lib as lib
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
    self.label = QLabel( lib.gui.constants.File_Constants.NO_FILE_SELECTED )
    self.label.setStyleSheet( lib.gui.styles.Style_Sheets.FILE_LABEL_UNSELECTED )

    layout.addWidget( self.button )
    layout.addWidget( self.label, 1 )
  # ============================================================================
  def set_file_path( self, path_ ):
    from pathlib import Path
    self.label.setText( Path( path_ ).name )
    self.label.setStyleSheet( lib.gui.styles.Style_Sheets.FILE_LABEL_SELECTED )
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
    self.init_ui()
  # ============================================================================
  def init_ui( self ):
    layout = QVBoxLayout()
    layout.setContentsMargins( 0, 0, 0, 0 )
    self.setLayout( layout )

    self.imaging_mode_widget = Imaging_Mode_Widget()
    self.imaging_mode_widget.mode_changed.connect( self.set_imaging_mode )
    layout.addWidget( self.imaging_mode_widget )

    params_group = QGroupBox( "Parameters" )
    params_layout = QFormLayout()
    params_group.setLayout( params_layout )

    self.criteria_combo = QComboBox()
    self.criteria_combo.addItems( lib.gui.constants.Parameter_Constants.CRITERIA_OPTIONS )
    params_layout.addRow( "Criteria:", self.criteria_combo )

    self.window_scale_spin = QDoubleSpinBox()
    self.window_scale_spin.setRange(
      lib.gui.constants.Parameter_Constants.WINDOW_SCALE_MIN,
      lib.gui.constants.Parameter_Constants.WINDOW_SCALE_MAX
    )
    self.window_scale_spin.setSingleStep( lib.gui.constants.Parameter_Constants.WINDOW_SCALE_STEP )
    self.window_scale_spin.setValue( lib.gui.constants.Parameter_Constants.WINDOW_SCALE_DEFAULT )
    self.window_scale_spin.setDecimals( lib.gui.constants.Parameter_Constants.WINDOW_SCALE_DECIMALS )
    params_layout.addRow( "Window Scale:", self.window_scale_spin )

    self.num_samples_spin = QSpinBox()
    self.num_samples_spin.setRange(
      lib.gui.constants.Parameter_Constants.NUM_SAMPLES_MIN,
      lib.gui.constants.Parameter_Constants.NUM_SAMPLES_MAX
    )
    self.num_samples_spin.setValue( lib.gui.constants.Parameter_Constants.NUM_SAMPLES_DEFAULT )
    params_layout.addRow( "Number Samples:", self.num_samples_spin )

    self.rank_combo = QComboBox()
    self.rank_combo.addItems( lib.gui.constants.Parameter_Constants.RANK_OPTIONS )
    params_layout.addRow( "Rank:", self.rank_combo )

    layout.addWidget( params_group )
  # ============================================================================
  def set_imaging_mode( self, mode_ ):
    self.imaging_mode = mode_
  # ===========================================================================
  def get_parameters( self ):
    return {
      'criteria': self.criteria_combo.currentText(),
      'window_scale': self.window_scale_spin.value(),
      'number_samples': self.num_samples_spin.value(),
      'rank': self.rank_combo.currentText(),
      'imaging_mode': self.imaging_mode
    }
#===============================================================================
class Icon_Button( QPushButton ):

  def __init__( self, icon_text_, tooltip_, parent_ = None ):
    super().__init__( icon_text_, parent_ )
    self.setToolTip( tooltip_ )
    self.setFixedSize(
      lib.gui.constants.UI_Constants.ICON_BUTTON_SIZE,
      lib.gui.constants.UI_Constants.ICON_BUTTON_SIZE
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