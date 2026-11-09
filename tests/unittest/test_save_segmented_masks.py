
import numpy as np
from lib.image_process import save_segmented_masks
# ==============================================================================
def test_writes_tif_and_png_per_roi( tmp_path ):
  rng = np.random.default_rng( 0 )
  auto_rois = {
    ( 0, 0 ): [ 1.5, rng.integers( 0, 256, size = ( 16, 16 ), dtype = np.uint8 ) ],
    ( 10, 10 ): [ 2.5, rng.integers( 0, 256, size = ( 16, 16 ), dtype = np.uint8 ) ],
  }

  output_filename = tmp_path / "sample"
  save_segmented_masks( auto_rois, "classic-contrast", str( output_filename ) )

  tif_files = sorted( tmp_path.glob( "*.tif" ) )
  png_files = sorted( tmp_path.glob( "*.png" ) )

  assert len( tif_files ) == len( auto_rois )
  assert len( png_files ) == len( auto_rois )

  for tif_file in tif_files:
    assert "criteria-classic-contrast" in tif_file.name
