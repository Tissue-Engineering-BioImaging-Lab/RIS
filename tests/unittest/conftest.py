
from pathlib import Path
import numpy as np
import pytest
from lib.image_process import load_any_image
from lib.log import Logger

TESTS_DIR = Path( __file__ ).resolve().parent
IMAGES_DIR = TESTS_DIR / "images"
# ==============================================================================
@pytest.fixture( scope = "session", autouse = True )
def configure_logger():
  """Quiet logging for the whole test session (writes to var/log/)."""
  Logger.configure( name_ = "pytest", level_ = 50 )
# ==============================================================================
@pytest.fixture( scope = "session" )
def sample_tif_paths():
  """Absolute paths of the real TIFF fixtures under tests/images/."""
  paths = sorted( str( path ) for path in IMAGES_DIR.glob( "*.tif" ) )
  assert len( paths ) > 0, "No .tif fixtures found under tests/images/"
  return paths
# ==============================================================================
@pytest.fixture( scope = "session" )
def sample_image_uint8( sample_tif_paths ):
  """The first real fixture, loaded and converted to 8-bit grayscale."""
  return load_any_image( sample_tif_paths[0] )
# ==============================================================================
@pytest.fixture( scope = "session" )
def sample_window_uint8( sample_image_uint8 ):
  """A small, fast-to-process crop of the real fixture."""
  return np.ascontiguousarray( sample_image_uint8[ 0:128, 0:128 ] )
# ==============================================================================
@pytest.fixture
def zero_window_uint8():
  return np.zeros( ( 64, 64 ), dtype = np.uint8 )
# ==============================================================================
@pytest.fixture
def max_window_uint8():
  return np.full( ( 64, 64 ), 255, dtype = np.uint8 )
# ==============================================================================
@pytest.fixture
def random_window_uint8():
  rng = np.random.default_rng( 0 )
  return rng.integers( 0, 256, size = ( 64, 64 ), dtype = np.uint8 )
