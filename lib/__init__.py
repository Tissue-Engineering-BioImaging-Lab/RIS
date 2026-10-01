from . import log
from . import constants
from . import image_process
from . import auto_roi
from . import processing
from . import misc

__all__ = [
  "log",
  "constants",
  "image_process",
  "auto_roi",
  "processing",
  "misc",
]

# ==============================================================================
# `lib.gui` is intentionally NOT imported eagerly above: it depends on
# PyQt6, which the webfront and headless batch entrypoints must not
# require. Desktop entrypoints import it explicitly, e.g.
# `from lib.gui import Auto_ROI_GUI_Window` (see gui.py).