
from pathlib import Path
from lib.constants import File_Constants
# ==============================================================================
VALID_EXTENSIONS = tuple( f".{ext}" for ext in File_Constants.VALID_IMAGE_FORMATS )
# ==============================================================================
def discover_images( folder_ ):
  """
  List absolute paths of every supported image file directly under folder_.

  Shared by the webfront and the headless batch CLI to mirror the
  extension-filtered `os.listdir` calls already used by the desktop GUI
  (lib/gui/main_window.py) and cli.py.

  Args:
    folder_ (str): candidate input folder

  Returns:
    list[str]: sorted absolute paths of supported images. Empty list if
      folder_ does not exist or is not a directory.
  """
  folder_path = Path( folder_ )

  if not folder_path.is_dir():
    return []

  return sorted(
    str( file ) for file in folder_path.iterdir()
    if file.is_file() and file.suffix.lower() in VALID_EXTENSIONS
  )
