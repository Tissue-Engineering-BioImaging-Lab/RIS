from base64 import b64decode
from pathlib import Path
import streamlit.components.v1 as components
from lib.constants import File_Constants
# ==============================================================================
FRONTEND_DIR = Path( __file__ ).resolve().parent / "frontend" / "folder_uploader"

VALID_EXTENSIONS = tuple(
  f".{ext}" for ext in File_Constants.VALID_IMAGE_FORMATS
)

_folder_uploader_component = components.declare_component(
  "folder_uploader",
  path = str( FRONTEND_DIR ),
)
# ==============================================================================
def folder_uploader( key_ = None ):
  """
  Render a webkitdirectory-based OS folder picker and return its value.

  Static Streamlit component (see
  lib/webapp/frontend/folder_uploader/index.html) requiring no JS build
  step: the browser lets the user pick an entire folder, base64-encodes
  every supported image file it contains and posts the result back to
  Python through the standard custom-component value channel.

  Args:
    key_ (str, optional): Streamlit widget key

  Returns:
    list[dict] | None: [{"relative_path": str, "data_base64": str}, ...]
      once a folder has been selected, otherwise None
  """
  return _folder_uploader_component(
    valid_extensions = list( File_Constants.VALID_IMAGE_FORMATS ),
    key = key_,
    default = None,
  )
# ==============================================================================
def save_uploaded_folder_files( uploaded_files_, destination_dir_ ):
  """
  Decode files returned by folder_uploader() and write them to disk.

  Preserves the picked folder's relative subfolder structure under
  destination_dir_. Files with an unsupported extension, or whose
  relative path would resolve outside destination_dir_, are skipped.

  Args:
    uploaded_files_ (list[dict]): value returned by folder_uploader()
    destination_dir_ (Path | str): directory to write extracted files
      into, created if missing

  Returns:
    list[str]: absolute paths of the saved image files, sorted
  """
  destination_dir = Path( destination_dir_ ).resolve()
  destination_dir.mkdir( parents = True, exist_ok = True )

  saved_paths = []

  for uploaded_file in uploaded_files_:
    relative_path = Path( uploaded_file[ "relative_path" ] )

    if relative_path.suffix.lower() not in VALID_EXTENSIONS:
      continue

    destination_path = ( destination_dir / relative_path ).resolve()

    if destination_dir not in destination_path.parents:
      continue

    destination_path.parent.mkdir( parents = True, exist_ok = True )
    destination_path.write_bytes( b64decode( uploaded_file[ "data_base64" ] ) )
    saved_paths.append( str( destination_path ) )

  return sorted( saved_paths )
