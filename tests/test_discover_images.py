
from pathlib import Path
from lib.image_process import discover_images
# ==============================================================================
def test_finds_supported_images_only( tmp_path ):
  ( tmp_path / "a.tif" ).write_bytes( b"fake" )
  ( tmp_path / "b.png" ).write_bytes( b"fake" )
  ( tmp_path / "c.txt" ).write_text( "not an image" )

  found = discover_images( str( tmp_path ) )

  names = sorted( Path( path ).name for path in found )
  assert names == [ "a.tif", "b.png" ]
# ==============================================================================
def test_missing_folder_returns_empty_list( tmp_path ):
  missing = tmp_path / "does_not_exist"
  assert discover_images( str( missing ) ) == []
# ==============================================================================
def test_finds_real_fixtures( sample_tif_paths ):
  found = discover_images( str( Path( sample_tif_paths[0] ).parent ) )
  assert set( found ) == set( sample_tif_paths )
