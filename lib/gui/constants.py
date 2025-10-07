
# ==============================================================================
class UIConstants:
  
  WINDOW_TITLE = "Auto-ROI Generator"
  WINDOW_MIN_WIDTH = 800
  WINDOW_MIN_HEIGHT = 400
  LOGO_HEIGHT = 80
  ICON_BUTTON_SIZE = 40
  LAYOUT_SPACING = 15
  BUTTON_SPACING = 10

# ==============================================================================
class ParameterConstants:
  
  WINDOW_SCALE_MIN = 0.0
  WINDOW_SCALE_MAX = 0.5
  WINDOW_SCALE_STEP = 0.01
  WINDOW_SCALE_DEFAULT = 0.25
  WINDOW_SCALE_DECIMALS = 2
  
  NUM_SAMPLES_MIN = 1
  NUM_SAMPLES_MAX = 10
  NUM_SAMPLES_DEFAULT = 5
  
  CRITERIA_OPTIONS = [
    "signal-energy",
    "signal-entropy",
    "signal-snr",
    "classic-contrast",
  ]
  
  RANK_OPTIONS = [
    "highest",
    "lowest",
    "random"
  ]
# ==============================================================================
class FileConstants:
  
  IMAGE_FILTER = "Image Files (*.png *.jpg *.jpeg *.tiff *.tif)"
  NO_FILE_SELECTED = "No file selected"
  NO_FOLDER_SELECTED = "No folder selected"
# ==============================================================================