
# ==============================================================================
class UI_Constants:
  
  WINDOW_TITLE = "Auto-ROI Generator"
  WINDOW_MIN_WIDTH = 800
  WINDOW_MIN_HEIGHT = 400
  LOGO_HEIGHT = 80
  ICON_BUTTON_SIZE = 40
  LAYOUT_SPACING = 15
  BUTTON_SPACING = 10

# ==============================================================================
class Parameter_Constants:
  
  WINDOW_SCALE_MIN = 0.0
  WINDOW_SCALE_MAX = 1.0
  WINDOW_SCALE_STEP = 0.01
  WINDOW_SCALE_DEFAULT = 0.25
  WINDOW_SCALE_DECIMALS = 2
  
  NUM_SAMPLES_MIN = 1
  NUM_SAMPLES_MAX = 100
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
class File_Constants:
  
  IMAGE_FILTER = "Image Files (*.png *.jpg *.jpeg *.tiff, *tiffile, *.tif, *.nd2, *.vsi, *.PNG *.JPG *.JPEG *.TIFF *.TIF *.ND2 *.VSI)"
  VALID_IMAGE_FORMATS = ["png", "jpg", "jpeg", "tiff", "tif", "tiffile", "nd2", "vsi"]
  NO_FILE_SELECTED = "No folder selected"
  NO_FOLDER_SELECTED = "No folder selected"
# ==============================================================================