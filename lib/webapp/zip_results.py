from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
# ==============================================================================
def build_results_zip_bytes( file_paths_, base_dir_ ):
  """
  Package a set of result files into an in-memory ZIP archive.

  Lets the Streamlit webfront offer a single-click download of a
  processing run's outputs without exposing the server's output volume
  to the browser directly: the archive is built in memory and handed to
  st.download_button as bytes.

  Args:
    file_paths_ (list[Path | str]): result files to include, e.g. the
      subset of an output folder produced by the current run
    base_dir_ (Path | str): directory file_paths_ are relative to; used
      to compute each archive entry's name so subfolder structure is
      preserved inside the ZIP

  Returns:
    bytes: contents of a ZIP archive containing every file in
      file_paths_. Empty archive bytes if file_paths_ is empty.
  """
  base_dir = Path( base_dir_ )
  buffer = BytesIO()

  with ZipFile( buffer, mode = "w", compression = ZIP_DEFLATED ) as archive:
    for file_path in file_paths_:
      file_path = Path( file_path )
      archive.write(
        file_path,
        arcname = str( file_path.relative_to( base_dir ) ),
      )

  return buffer.getvalue()
