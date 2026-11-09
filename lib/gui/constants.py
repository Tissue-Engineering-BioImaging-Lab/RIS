
from lib.constants import (
  Image_Modes,
  Parameter_Constants,
  File_Constants,
)
# ==============================================================================
# Image_Modes, Parameter_Constants and File_Constants live in lib/constants.py
# (no PyQt dependency) so the webfront and headless batch CLI can reuse the
# exact same option lists/defaults without pulling in PyQt6. Re-exported
# here so existing `from lib.gui import constants` call sites are unchanged.
__all__ = [
  "Image_Modes",
  "Parameter_Constants",
  "File_Constants",
  "UI_Constants",
]
# ==============================================================================
class UI_Constants:

  WINDOW_TITLE = "Auto-ROI Generator"
  WINDOW_MIN_WIDTH = 440
  WINDOW_MIN_HEIGHT = 570
  WINDOW_DEFAULT_WIDTH = 480
  WINDOW_DEFAULT_HEIGHT = 570
  LOGO_HEIGHT = 56
  ICON_BUTTON_SIZE = 40
  LAYOUT_SPACING = 8
  BUTTON_SPACING = 10
# ==============================================================================
