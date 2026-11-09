import sys
from pathlib import Path
import numpy as np
import pytest
from PIL import Image

sys.path.insert( 0, str( Path( __file__ ).resolve().parent / "images" ) )

from synthetic_common import create_background, finalize_image, save_png
from plot_energy_spots import draw_spots
from plot_contrast_fibres import draw_fibres
from plot_entropy_substructures import draw_substructures

SIZE = 256
DRAWERS = [ draw_spots, draw_fibres, draw_substructures ]
# ==============================================================================
@pytest.mark.parametrize( "draw_fn", DRAWERS )
def test_layer_is_bounded_and_non_empty( draw_fn ):
  layer = draw_fn( np.random.default_rng( 0 ), SIZE )
  assert layer.shape == ( SIZE, SIZE )
  assert 0.0 <= layer.min( ) and layer.max( ) <= 255.0
  assert layer.max( ) > 0.0
# ==============================================================================
@pytest.mark.parametrize( "draw_fn", DRAWERS )
def test_same_seed_is_deterministic( draw_fn ):
  first = draw_fn( np.random.default_rng( 3 ), SIZE )
  second = draw_fn( np.random.default_rng( 3 ), SIZE )
  assert np.array_equal( first, second )
# ==============================================================================
def test_empty_layers_are_allowed():
  assert draw_spots( np.random.default_rng( 0 ), SIZE, n_spots_ = 0 ).max( ) == 0.0
# ==============================================================================
def test_finalize_returns_uint8():
  rng = np.random.default_rng( 0 )
  background = create_background( rng, size_ = SIZE )
  image = finalize_image( background, np.zeros_like( background ) )
  assert image.dtype == np.uint8 and image.shape == ( SIZE, SIZE )
# ==============================================================================
def test_finalize_rejects_shape_mismatch():
  with pytest.raises( AssertionError ):
    finalize_image( np.zeros( ( 4, 4 ) ), np.zeros( ( 5, 5 ) ) )
# ==============================================================================
def test_save_png_writes_dpi( tmp_path ):
  path = save_png( np.zeros( ( 8, 8 ), dtype = np.uint8 ), tmp_path / "a.png" )
  with Image.open( path ) as image:
    assert image.mode == "L"
    assert round( image.info[ "dpi" ][ 0 ] ) == 300
# ==============================================================================
def test_save_png_rejects_float( tmp_path ):
  with pytest.raises( AssertionError ):
    save_png( np.zeros( ( 8, 8 ), dtype = np.float32 ), tmp_path / "a.png" )
