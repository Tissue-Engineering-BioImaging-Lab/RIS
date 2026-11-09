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
# `lib.gui` and `lib.ai_mode` are intentionally NOT imported eagerly above.
#
# `lib.gui` depends on PyQt6, which the webfront and headless batch
# entrypoints must not require. Desktop entrypoints import it explicitly,
# e.g. `from lib.gui import Auto_ROI_GUI_Window` (see gui.py).
#
# `lib.ai_mode` is a hard dependency (torch/micro-sam are always installed,
# unlike PyQt6), but importing it still costs real time (loading torch and
# micro-sam's own import chain) - a cost every classic-mode caller would
# otherwise pay for free on every `import lib`, including every fresh
# ProcessPoolExecutor worker process spawned for a classic-mode batch run.
# Call sites that actually dispatch to AI-mode import it explicitly, e.g.
# `from lib.ai_mode import ai_mode` (see lib/processing/process_image_worker.py).