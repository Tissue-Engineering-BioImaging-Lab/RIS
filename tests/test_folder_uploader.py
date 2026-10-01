
from base64 import b64encode
from lib.webapp import save_uploaded_folder_files
# ==============================================================================
def encode( content_ ):
  return b64encode( content_ ).decode( "ascii" )
# ==============================================================================
def test_preserves_subfolder_structure_for_valid_images( tmp_path ):
  uploaded_files = [
    { "relative_path": "myfolder/a.png", "data_base64": encode( b"img-a" ) },
    { "relative_path": "myfolder/sub/b.tif", "data_base64": encode( b"img-b" ) },
  ]

  saved_paths = save_uploaded_folder_files( uploaded_files, tmp_path / "dest" )

  assert len( saved_paths ) == 2
  assert ( tmp_path / "dest" / "myfolder" / "a.png" ).read_bytes() == b"img-a"
  assert ( tmp_path / "dest" / "myfolder" / "sub" / "b.tif" ).read_bytes() == b"img-b"
# ==============================================================================
def test_skips_unsupported_extensions( tmp_path ):
  uploaded_files = [
    { "relative_path": "myfolder/notes.txt", "data_base64": encode( b"hello" ) },
    { "relative_path": "myfolder/a.png", "data_base64": encode( b"img-a" ) },
  ]

  saved_paths = save_uploaded_folder_files( uploaded_files, tmp_path / "dest" )

  assert len( saved_paths ) == 1
  assert saved_paths[ 0 ].endswith( "a.png" )
# ==============================================================================
def test_rejects_path_traversal( tmp_path ):
  uploaded_files = [
    { "relative_path": "../escape.png", "data_base64": encode( b"img" ) },
  ]

  saved_paths = save_uploaded_folder_files( uploaded_files, tmp_path / "dest" )

  assert saved_paths == []
  assert not ( tmp_path / "escape.png" ).exists()
