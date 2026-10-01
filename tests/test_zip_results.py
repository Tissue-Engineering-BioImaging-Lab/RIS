
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
from lib.webapp import build_results_zip_bytes
# ==============================================================================
def test_zips_files_with_paths_relative_to_base_dir( tmp_path ):
  ( tmp_path / "sub" ).mkdir()
  file_a = tmp_path / "a.png"
  file_b = tmp_path / "sub" / "b.png"
  file_a.write_bytes( b"image-a" )
  file_b.write_bytes( b"image-b" )

  zip_bytes = build_results_zip_bytes( [ file_a, file_b ], tmp_path )

  with ZipFile( BytesIO( zip_bytes ) ) as archive:
    names = sorted( archive.namelist() )
    assert names == sorted( [ "a.png", str( Path( "sub" ) / "b.png" ) ] )
    assert archive.read( "a.png" ) == b"image-a"
# ==============================================================================
def test_empty_file_list_produces_empty_archive( tmp_path ):
  zip_bytes = build_results_zip_bytes( [], tmp_path )

  with ZipFile( BytesIO( zip_bytes ) ) as archive:
    assert archive.namelist() == []
