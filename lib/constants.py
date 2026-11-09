
from enum import Enum
# ==============================================================================
class Image_Modes( Enum ):
  FLUORESCENT = "Fluorescent"
  BRIGHTFIELD = "Brightfield"
  DARKFIELD = "Darkfield"
# ==============================================================================
class Parameter_Constants:

  WINDOW_SCALE_MIN = 0.0
  WINDOW_SCALE_MAX = 1.0
  WINDOW_SCALE_STEP = 0.01
  WINDOW_SCALE_DEFAULT = 0.25
  WINDOW_SCALE_DECIMALS = 2

  JUMP_STEP_MIN = 0.01
  JUMP_STEP_MAX = 1.0
  JUMP_STEP_STEP = 0.01
  JUMP_STEP_DEFAULT = 0.02
  JUMP_STEP_DECIMALS = 2

  NUM_SAMPLES_MIN = 1
  NUM_SAMPLES_MAX = 100
  NUM_SAMPLES_DEFAULT = 5

  SIGNAL_ENERGY = "signal-energy"
  SIGNAL_ENTROPY = "signal-entropy"
  CLASSIC_CONTRAST = "classic-contrast"

  CRITERIA_OPTIONS = [
    SIGNAL_ENERGY,
    SIGNAL_ENTROPY,
    CLASSIC_CONTRAST,
  ]

  RANK_HIHEST = "highest"
  RANK_LOWEST = "lowest"
  RANK_RANDOM = "random"

  RANK_OPTIONS = [
    RANK_HIHEST,
    RANK_LOWEST,
    RANK_RANDOM
  ]

  RIS_MODE_CLASSIC = "classic"
  RIS_MODE_AI = "ai-mode"

  RIS_MODE_OPTIONS = [
    RIS_MODE_CLASSIC,
    RIS_MODE_AI,
  ]

  RIS_MODE_DEFAULT = RIS_MODE_CLASSIC

  RIS_FILE_TAG_CLASSIC = "ris-classic"
  RIS_FILE_TAG_AI = "ris-ai"
# ==============================================================================
# AI-mode's segmentation model type, segmentation mode, and minimum segment
# area are not user-configurable - fixed in-code constants, not exposed on
# any facade. See lib/ai_mode/load_segmentation_model.py's DEFAULT_MODEL_TYPE
# / DEFAULT_SEGMENTATION_MODE and lib/ai_mode/calculate_segment_centroids.py's
# DEFAULT_MIN_AREA.
# ==============================================================================
class File_Constants:

  IMAGE_FILTER = "Image Files (*.png *.jpg *.jpeg *.tif *.tiff *.PNG *.JPG *.JPEG *.TIF *.TIFF)"
  VALID_IMAGE_FORMATS = ["png", "jpg", "jpeg", "tif", "tiff"]
  NO_FILE_SELECTED = "No folder selected"
  NO_FOLDER_SELECTED = "No folder selected"
# ==============================================================================
