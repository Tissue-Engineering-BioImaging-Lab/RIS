
from pathlib import Path
from lib.gui import (
  styles,
  constants,
)
from PyQt6.QtGui import QIcon
from PyQt6.QtCore import (
  Qt,
  QSize,
  pyqtSignal,
)
from PyQt6.QtWidgets import (
  QWidget,
  QVBoxLayout,
  QHBoxLayout,
  QPushButton,
  QToolButton,
  QButtonGroup,
  QLabel,
  QComboBox,
  QDoubleSpinBox,
  QSpinBox,
  QGroupBox,
  QFormLayout
)
FIELD_WIDTH : int = 170
ICON_DIR : Path = Path( __file__ ).resolve().parents[2] / "docs" / "art" / "icon"
MODE_ICON_WIDTH : int = 160
MODE_ICON_HEIGHT : int = 60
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
    self.ris_mode = constants.Parameter_Constants.RIS_MODE_DEFAULT
    self.init_ui()
  # ============================================================================
  def init_ui( self ):
    layout = QVBoxLayout()
    layout.setContentsMargins( 0, 0, 0, 0 )
    self.setLayout( layout )

    self.ris_mode_widget = Ris_Mode_Widget()
    self.ris_mode_widget.mode_changed.connect( self.set_ris_mode )
    layout.addWidget( self.ris_mode_widget )

    params_group = QGroupBox( "Parameters" )
    params_layout = QFormLayout()
    params_layout.setFieldGrowthPolicy(
      QFormLayout.FieldGrowthPolicy.FieldsStayAtSizeHint
    )
    params_layout.setLabelAlignment( Qt.AlignmentFlag.AlignLeft )
    params_group.setLayout( params_layout )

    self.imaging_mode_combo = QComboBox()
    self.imaging_mode_combo.addItems(
      [ mode_.value for mode_ in constants.Image_Modes ]
    )
    self.imaging_mode_combo.setCurrentText(
      constants.Image_Modes.FLUORESCENT.value
    )
    self.imaging_mode_combo.setFixedWidth( FIELD_WIDTH )
    params_layout.addRow( "Image Mode:", self.imaging_mode_combo )

    self.criteria_combo = QComboBox()
    self.criteria_combo.addItems( constants.Parameter_Constants.CRITERIA_OPTIONS )
    self.criteria_combo.setFixedWidth( FIELD_WIDTH )
    params_layout.addRow( "Criteria:", self.criteria_combo )

    self.window_scale_spin = QDoubleSpinBox()
    self.window_scale_spin.setRange(
      constants.Parameter_Constants.WINDOW_SCALE_MIN,
      constants.Parameter_Constants.WINDOW_SCALE_MAX
    )
    self.window_scale_spin.setSingleStep( constants.Parameter_Constants.WINDOW_SCALE_STEP )
    self.window_scale_spin.setValue( constants.Parameter_Constants.WINDOW_SCALE_DEFAULT )
    self.window_scale_spin.setDecimals( constants.Parameter_Constants.WINDOW_SCALE_DECIMALS )
    self.window_scale_spin.setFixedWidth( FIELD_WIDTH )
    params_layout.addRow( "Window Scale:", self.window_scale_spin )

    self.jump_step_spin = QDoubleSpinBox()
    self.jump_step_spin.setRange(
      constants.Parameter_Constants.JUMP_STEP_MIN,
      constants.Parameter_Constants.JUMP_STEP_MAX
    )
    self.jump_step_spin.setSingleStep( constants.Parameter_Constants.JUMP_STEP_STEP )
    self.jump_step_spin.setDecimals( constants.Parameter_Constants.JUMP_STEP_DECIMALS )
    self.jump_step_spin.setValue( constants.Parameter_Constants.JUMP_STEP_DEFAULT )
    self.jump_step_spin.setFixedWidth( FIELD_WIDTH )
    self.jump_step_spin.setToolTip(
      "Sliding-window stride as a fraction of the window side"
    )
    params_layout.addRow( "Jump Step:", self.jump_step_spin )

    self.num_samples_spin = QSpinBox()
    self.num_samples_spin.setRange(
      constants.Parameter_Constants.NUM_SAMPLES_MIN,
      constants.Parameter_Constants.NUM_SAMPLES_MAX
    )
    self.num_samples_spin.setValue( constants.Parameter_Constants.NUM_SAMPLES_DEFAULT )
    self.num_samples_spin.setFixedWidth( FIELD_WIDTH )
    params_layout.addRow( "Number Samples:", self.num_samples_spin )

    self.rank_combo = QComboBox()
    self.rank_combo.addItems( constants.Parameter_Constants.RANK_OPTIONS )
    self.rank_combo.setFixedWidth( FIELD_WIDTH )
    params_layout.addRow( "Rank:", self.rank_combo )

    layout.addWidget( params_group )
  # ============================================================================
  def set_ris_mode( self, mode_ ):
    self.ris_mode = mode_
  # ===========================================================================
  def get_parameters( self ):
    return {
      'criteria': self.criteria_combo.currentText(),
      'window_scale': self.window_scale_spin.value(),
      'jump_step': self.jump_step_spin.value(),
      'number_samples': self.num_samples_spin.value(),
      'rank': self.rank_combo.currentText(),
      'imaging_mode': self.imaging_mode_combo.currentText(),
      'ris_mode': self.ris_mode,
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
class Ris_Mode_Widget( QWidget ):
  # >> Select between the sliding-window (classic) and segmentation-guided
  # >> (AI) ROI-selection engines through mutually exclusive icon buttons.
  mode_changed = pyqtSignal( str )

  def __init__( self, parent_ = None ):
    super().__init__( parent_ )
    self.init_ui()
  # ============================================================================
  def build_icon_button( self, icon_path_, tooltip_ ):
    button = QToolButton()
    button.setIcon( QIcon( str( icon_path_ ) ) )
    button.setIconSize( QSize( MODE_ICON_WIDTH, MODE_ICON_HEIGHT ) )
    button.setToolTip( tooltip_ )
    button.setCheckable( True )
    button.setCursor( Qt.CursorShape.PointingHandCursor )
    button.setStyleSheet( styles.Style_Sheets.MODE_ICON_BUTTON )
    return button
  # ============================================================================
  def init_ui( self ):
    layout = QVBoxLayout()
    layout.setContentsMargins( 0, 0, 0, 0 )
    self.setLayout( layout )

    mode_group = QGroupBox( "RIS Mode" )
    mode_layout = QHBoxLayout()
    mode_group.setLayout( mode_layout )

    self.button_group = QButtonGroup( self )
    self.button_group.setExclusive( True )

    self.classic_button = self.build_icon_button(
      ICON_DIR / "ris-classic.png", "RIS-classic (sliding-window)"
    )
    self.ai_mode_button = self.build_icon_button(
      ICON_DIR / "RIS-AI.png", "RIS-AI (segmentation-guided)"
    )

    self.button_group.addButton( self.classic_button )
    self.button_group.addButton( self.ai_mode_button )

    self.classic_button.setChecked( True )

    mode_layout.addWidget( self.classic_button )
    mode_layout.addWidget( self.ai_mode_button )
    mode_layout.addStretch()

    layout.addWidget( mode_group )

    self.classic_button.toggled.connect( self.on_mode_changed )
    self.ai_mode_button.toggled.connect( self.on_mode_changed )
  # ============================================================================
  def on_mode_changed( self ):

    selected_mode = self.get_selected_mode()

    if selected_mode is not None:
      self.mode_changed.emit( selected_mode )
  # ============================================================================
  def get_selected_mode( self ):

    if self.classic_button.isChecked():
      return constants.Parameter_Constants.RIS_MODE_CLASSIC

    elif self.ai_mode_button.isChecked():
      return constants.Parameter_Constants.RIS_MODE_AI

    return None
# ==============================================================================
