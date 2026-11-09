
import pytest
import numpy as np
from lib.image_process import load_any_image
# ==============================================================================
def test_loads_real_tiff_as_uint8_grayscale( sample_tif_paths ):
  for path in sample_tif_paths:
    image = load_any_image( path )
    assert image.dtype == np.uint8
    assert image.ndim == 2
    assert image.shape[0] > 0 and image.shape[1] > 0
# ==============================================================================
def test_unsupported_format_raises( tmp_path ):
  bogus_file = tmp_path / "not_an_image.txt"
  bogus_file.write_text( "not an image" )

  with pytest.raises( ValueError ):
    load_any_image( str( bogus_file ) )
# ==============================================================================
def test_missing_file_raises( tmp_path ):
  missing_file = tmp_path / "missing.tif"

  with pytest.raises( FileNotFoundError ):
    load_any_image( str( missing_file ) )
