
from os import environ
from pathlib import Path
from shutil import copyfileobj
from datetime import datetime
from lib.log import Logger
from lib.constants import Parameter_Constants, File_Constants, Image_Modes
from lib.image_process import discover_images
from lib.webapp import (
  run_processing,
  build_results_zip_bytes,
  folder_uploader,
  save_uploaded_folder_files,
)
import streamlit as st
# ==============================================================================
version = 1
patched = 0
released = 0
# ==============================================================================
__author__    = "Guilherme Contesini dos Santos"
__copyright__ = f"Copyright (c) 2025 {__author__}"
__license__   = "GLPv3"
__version__   = f"{released}.{patched}.{version}"
__email__     = "gcontesini@gmail.com"
__status__    = "under development"
# ==============================================================================
TEB_URL = "https://www.teb-lab.com/"
TEB_GITHUB_URL = "https://github.com/Tissue-Engineering-BioImaging-Lab/auto_roi_analysis/discussions"

SCRIPT_DIR = Path( __file__ ).resolve().parent
TEB_LOGO_LABEL = SCRIPT_DIR / "docs" / "art" / "label" / "teb_label_auto-roi-saris.png"

DEFAULT_INPUT_DIR = environ.get( "AUTO_ROI_INPUT_DIR", "./input" )
DEFAULT_OUTPUT_DIR = environ.get( "AUTO_ROI_OUTPUT_DIR", "./output" )
# ==============================================================================
Logger.configure( name_ = "webapp", level_ = 20 )
log = Logger.get_logger()
# ==============================================================================
st.set_page_config(
  page_title = "Auto-ROI Generator",
  page_icon = "🔬",
  layout = "centered",
)

if TEB_LOGO_LABEL.exists():
  st.image( str( TEB_LOGO_LABEL ), width = 300 )

st.title( "Auto-ROI Generator" )
st.caption( "Scale-Aware Region Identification System (SARIS) — webfront" )

# ------------------------------------------------------------------ sidebar
with st.sidebar:
  st.header( "Auto-ROI Generator" )

  with st.expander( "✉️ Contact Us" ):
    st.write( f"You are always welcome to reach out via our website:\n\n{TEB_URL}" )

  with st.expander( "🐞 Report Bug" ):
    st.write(
      f"TEB Auto-RoI software: {__version__}\n\n"
      f"To report a bug please visit our GitHub discussion page:\n\n{TEB_GITHUB_URL}"
    )

  with st.expander( "🛈 Information" ):
    st.write( "The documentation can be found in the project's README and docs/ folder." )

  st.divider()
  st.caption( "Prefer the desktop app? Run `just start` for the PyQt6 GUI." )

# ------------------------------------------------------------- session state
if "run_result" not in st.session_state:
  st.session_state.run_result = None
if "run_output_files" not in st.session_state:
  st.session_state.run_output_files = []
if "run_zip_bytes" not in st.session_state:
  st.session_state.run_zip_bytes = None
if "run_zip_filename" not in st.session_state:
  st.session_state.run_zip_filename = None
if "staged_signature" not in st.session_state:
  st.session_state.staged_signature = None
if "staged_image_list" not in st.session_state:
  st.session_state.staged_image_list = []

# --------------------------------------------------------------- file input
st.subheader( "1. Select Images" )

input_mode = st.radio(
  "Input source",
  ( "Server Folder Path", "Upload Files", "Upload Folder" ),
  horizontal = True,
)

image_list = []

if input_mode == "Server Folder Path":
  input_folder = st.text_input( "Input folder", value = DEFAULT_INPUT_DIR )
  image_list = discover_images( input_folder )

  if input_folder and not image_list:
    st.warning( f"No supported images found in {input_folder}" )
  elif image_list:
    with st.expander( f"{len( image_list )} image(s) found" ):
      for image_path in image_list:
        st.write( Path( image_path ).name )

elif input_mode == "Upload Files":
  uploaded_files = st.file_uploader(
    "Drag and drop images here",
    type = File_Constants.VALID_IMAGE_FORMATS,
    accept_multiple_files = True,
  )

  if uploaded_files:
    signature = tuple( ( f.name, f.size ) for f in uploaded_files )

    if signature != st.session_state.staged_signature:
      upload_dir = Path( DEFAULT_OUTPUT_DIR ) / "_uploads" / datetime.now().strftime( "%Y%m%d_%H%M%S" )
      upload_dir.mkdir( parents = True, exist_ok = True )

      staged_image_list = []
      for uploaded_file in uploaded_files:
        destination = upload_dir / uploaded_file.name
        with open( destination, "wb" ) as file_handle:
          copyfileobj( uploaded_file, file_handle )
        staged_image_list.append( str( destination ) )

      st.session_state.staged_signature = signature
      st.session_state.staged_image_list = staged_image_list

    image_list = st.session_state.staged_image_list
    st.success( f"{len( image_list )} file(s) staged for processing." )

else:
  st.caption( "Pick a folder from your computer; subfolders are included." )
  uploaded_folder_files = folder_uploader( key_ = "folder_uploader" )

  if uploaded_folder_files:
    signature = tuple(
      ( f[ "relative_path" ], len( f[ "data_base64" ] ) )
      for f in uploaded_folder_files
    )

    if signature != st.session_state.staged_signature:
      upload_dir = Path( DEFAULT_OUTPUT_DIR ) / "_uploads" / datetime.now().strftime( "%Y%m%d_%H%M%S" )
      staged_image_list = save_uploaded_folder_files( uploaded_folder_files, upload_dir )

      st.session_state.staged_signature = signature
      st.session_state.staged_image_list = staged_image_list

    image_list = st.session_state.staged_image_list

    if image_list:
      st.success( f"{len( image_list )} image(s) staged for processing." )
    else:
      st.warning( "No supported image files found in the selected folder." )

# -------------------------------------------------------------- output path
st.subheader( "2. Select Output Folder" )
output_folder = st.text_input( "Output folder (always a server-side path)", value = DEFAULT_OUTPUT_DIR )

# -------------------------------------------------------------- parameters
st.subheader( "3. Set Parameters" )

imaging_mode = st.radio(
  "Imaging Mode",
  tuple( mode.value for mode in Image_Modes ),
  horizontal = True,
)

SARIS_MODE_LABELS = { "SARIS-classic": Parameter_Constants.SARIS_MODE_CLASSIC, "SARIS-AI-mode": Parameter_Constants.SARIS_MODE_AI }

saris_mode_label = st.radio(
  "SARIS Mode",
  tuple( SARIS_MODE_LABELS.keys() ),
  horizontal = True,
)
saris_mode = SARIS_MODE_LABELS[ saris_mode_label ]

col_left, col_right = st.columns( 2 )

with col_left:
  criteria = st.selectbox( "Criteria", Parameter_Constants.CRITERIA_OPTIONS )
  window_scale = st.slider(
    "Window Scale",
    min_value = Parameter_Constants.WINDOW_SCALE_MIN,
    max_value = Parameter_Constants.WINDOW_SCALE_MAX,
    value = Parameter_Constants.WINDOW_SCALE_DEFAULT,
    step = Parameter_Constants.WINDOW_SCALE_STEP,
  )

with col_right:
  rank = st.selectbox( "Rank", Parameter_Constants.RANK_OPTIONS )
  number_samples = st.number_input(
    "Number of Samples",
    min_value = Parameter_Constants.NUM_SAMPLES_MIN,
    max_value = Parameter_Constants.NUM_SAMPLES_MAX,
    value = Parameter_Constants.NUM_SAMPLES_DEFAULT,
  )

params = {
  "criteria": criteria,
  "window_scale": window_scale,
  "number_samples": int( number_samples ),
  "rank": rank,
  "imaging_mode": imaging_mode,
  "saris_mode": saris_mode,
}

# ------------------------------------------------------------------- start
st.subheader( "4. Start" )

start_disabled = not image_list or not output_folder

if st.button( "Start", type = "primary", disabled = start_disabled ):

  Path( output_folder ).mkdir( parents = True, exist_ok = True )
  output_path = Path( output_folder )
  # Output filenames are deterministic (input name + criteria + window
  # scale, no run id), so re-processing the same image overwrites a file
  # at the same path — track mtimes, not just path existence, so an
  # in-place overwrite still counts as "produced by this run".
  mtimes_before_run = {
    path: path.stat().st_mtime
    for path in output_path.rglob( "*" ) if path.is_file()
  }

  progress_bar = st.progress( 0.0, text = "Starting..." )
  status_text = st.empty()
  warnings_container = st.container()

  total_images = len( image_list )

  def on_progress( completed_count_, image_file_, status_, error_msg_ ):
    filename = Path( image_file_ ).name
    progress_bar.progress(
      completed_count_ / total_images,
      text = f"Processed {completed_count_} / {total_images} : {filename}",
    )
    status_text.text( f"Last processed: {filename}" )

    if status_ == "error":
      warnings_container.warning( f"Failed to process {filename}: {error_msg_}" )

  log.info(
    f"USER: Processing start. Input: {len( image_list )} images. "
    f"Output: {output_folder}. Parameters: {params}"
  )
  Logger.flush_all()

  try:
    result = run_processing(
      image_list,
      params,
      output_folder,
      progress_callback_ = on_progress,
    )
    st.session_state.run_result = result

    st.session_state.run_output_files = sorted(
      path for path in output_path.rglob( "*" )
      if path.is_file() and mtimes_before_run.get( path ) != path.stat().st_mtime
    )

    if st.session_state.run_output_files:
      st.session_state.run_zip_bytes = build_results_zip_bytes(
        st.session_state.run_output_files, output_path
      )
      st.session_state.run_zip_filename = (
        f"auto_roi_results_{datetime.now().strftime( '%Y%m%d_%H%M%S' )}.zip"
      )
    else:
      st.session_state.run_zip_bytes = None
      st.session_state.run_zip_filename = None

  except Exception as e:
    log.error( f"Pipeline initialization failed: {e}" )
    Logger.flush_all()
    st.error( f"Processing failed to start: {e}" )
    st.session_state.run_result = None
    st.session_state.run_output_files = []
    st.session_state.run_zip_bytes = None
    st.session_state.run_zip_filename = None

# -------------------------------------------------------------------- results
result = st.session_state.run_result

if result is not None:
  st.subheader( "5. Results" )

  success_count = result[ "processed" ] - len( result[ "errors" ] )
  st.success(
    f"Finished: {success_count} / {result[ 'processed' ]} image(s) processed successfully."
  )

  if result[ "errors" ]:
    with st.expander( f"{len( result[ 'errors' ] )} error(s)" ):
      for image_file, error_msg in result[ "errors" ]:
        st.write( f"**{Path( image_file ).name}**: {error_msg}" )

  run_output_files = st.session_state.run_output_files

  if st.session_state.run_zip_bytes:
    st.download_button(
      "⬇️ Download Results (.zip)",
      data = st.session_state.run_zip_bytes,
      file_name = st.session_state.run_zip_filename,
      mime = "application/zip",
    )

  new_pngs = [ path for path in run_output_files if path.suffix.lower() == ".png" ]

  for png_path in new_pngs:
    st.image( str( png_path ), caption = png_path.name )

  with st.expander( f"Output files from this run ({len( run_output_files )})" ):
    for file_path in run_output_files:
      st.write( file_path.name )

  output_path = Path( output_folder )
  if output_path.is_dir():
    with st.expander( "Browse all files in output folder" ):
      for file_path in sorted( output_path.rglob( "*" ) ):
        if file_path.is_file():
          st.write( str( file_path.relative_to( output_path ) ) )
