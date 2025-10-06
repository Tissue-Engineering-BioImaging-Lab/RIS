
from PyQt6.QtWidgets import (
  QWidget,
  QVBoxLayout,
  QHBoxLayout,
  QPushButton,
  QLabel,
  QComboBox,
  QDoubleSpinBox,
  QSpinBox,
  QGroupBox,
  QFormLayout
)
from PyQt6.QtCore import Qt, pyqtSignal
import lib as lib
#===============================================================================
class FileSelectionWidget( QWidget ):
  
  file_selected = pyqtSignal( str )
  
  def __init__( self, button_text_, parent_ = None ):
    super().__init__( parent_ )
    self.button_text = button_text_
    self.init_ui()
    
  def init_ui( self ):
    layout = QHBoxLayout()
    layout.setContentsMargins( 0, 0, 0, 0 )
    self.setLayout( layout )
    
    self.button = QPushButton( self.button_text )
    self.label = QLabel( lib.gui.constants.FileConstants.NO_FILE_SELECTED )
    self.label.setStyleSheet( lib.gui.styles.StyleSheets.FILE_LABEL_UNSELECTED )
    
    layout.addWidget( self.button )
    layout.addWidget( self.label, 1 )
    
  def set_file_path( self, path_ ):
    from pathlib import Path
    self.label.setText( Path( path_ ).name )
    self.label.setStyleSheet( lib.gui.styles.StyleSheets.FILE_LABEL_SELECTED )
    self.file_selected.emit( path_ )
    
  def get_button( self ):
    return self.button
#===============================================================================
class ParametersWidget( QWidget ):
  
  def __init__( self, parent_ = None ):
    super().__init__( parent_ )
    self.init_ui()
    
  def init_ui( self ):
    layout = QVBoxLayout()
    layout.setContentsMargins( 0, 0, 0, 0 )
    self.setLayout( layout )
    
    params_group = QGroupBox( "Parameters" )
    params_layout = QFormLayout()
    params_group.setLayout( params_layout )
    
    self.criteria_combo = QComboBox()
    self.criteria_combo.addItems( lib.gui.constants.ParameterConstants.CRITERIA_OPTIONS )
    params_layout.addRow( "Criteria:", self.criteria_combo )
    
    self.window_scale_spin = QDoubleSpinBox()
    self.window_scale_spin.setRange(
      lib.gui.constants.ParameterConstants.WINDOW_SCALE_MIN,
      lib.gui.constants.ParameterConstants.WINDOW_SCALE_MAX
    )
    self.window_scale_spin.setSingleStep( lib.gui.constants.ParameterConstants.WINDOW_SCALE_STEP )
    self.window_scale_spin.setValue( lib.gui.constants.ParameterConstants.WINDOW_SCALE_DEFAULT )
    self.window_scale_spin.setDecimals( lib.gui.constants.ParameterConstants.WINDOW_SCALE_DECIMALS )
    params_layout.addRow( "Window Scale:", self.window_scale_spin )
    
    self.num_samples_spin = QSpinBox()
    self.num_samples_spin.setRange(
      lib.gui.constants.ParameterConstants.NUM_SAMPLES_MIN,
      lib.gui.constants.ParameterConstants.NUM_SAMPLES_MAX
    )
    self.num_samples_spin.setValue( lib.gui.constants.ParameterConstants.NUM_SAMPLES_DEFAULT )
    params_layout.addRow( "Number Samples:", self.num_samples_spin )
    
    self.rank_combo = QComboBox()
    self.rank_combo.addItems( lib.gui.constants.ParameterConstants.RANK_OPTIONS )
    params_layout.addRow( "Rank:", self.rank_combo )
    
    layout.addWidget( params_group )
    
  def get_parameters( self ):
    return {
      'criteria': self.criteria_combo.currentText(),
      'window_scale': self.window_scale_spin.value(),
      'num_samples': self.num_samples_spin.value(),
      'rank': self.rank_combo.currentText()
    }
#===============================================================================
class IconButton( QPushButton ):
  
  def __init__( self, icon_text_, tooltip_, parent_ = None ):
    super().__init__( icon_text_, parent_ )
    self.setToolTip( tooltip_ )
    self.setFixedSize(
      lib.gui.constants.UIConstants.ICON_BUTTON_SIZE,
      lib.gui.constants.UIConstants.ICON_BUTTON_SIZE
    )
#===============================================================================