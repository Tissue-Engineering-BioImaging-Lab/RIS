"""Shared helpers for the synthetic test image generators."""

import argparse
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

ROOT_DIR: Path = Path( __file__ ).resolve().parents[2]
if str( ROOT_DIR ) not in sys.path:
  sys.path.insert( 0, str( ROOT_DIR ) )

from lib.log import Logger

IMAGE_SIZE : int = 1024
DEFAULT_N_IMAGES : int = 10
DEFAULT_SEED : int = 0
DEFAULT_DPI : int = 300
DEFAULT_BG_MU : float = 20.0
DEFAULT_BG_SIGMA : float = 5.0
DEFAULT_FILTER_SIGMA : float = 1.0
SYNTHETIC_DIR : Path = Path( __file__ ).resolve().parent / "synthetic"
# ==============================================================================
def create_background(
  rng_ : np.random.Generator,
  bg_mu_ : float = DEFAULT_BG_MU,
  bg_sigma_ : float = DEFAULT_BG_SIGMA,
  size_ : int = IMAGE_SIZE,
) -> np.ndarray:

  """
  Create a low-level Gaussian-distributed background.

  Args:
    rng_ (np.random.Generator): Seeded random generator.
    bg_mu_ (float): Mean background level in gray levels (0-255).
    bg_sigma_ (float): Background standard deviation (>= 0).
    size_ (int): Side length of the square image in pixels.

  Returns:
    np.ndarray: float32 array (size_, size_), unclipped.

  Raises:
    AssertionError: If bg_sigma_ < 0 or size_ < 1.
  """

  assert bg_sigma_ >= 0.0, "bg_sigma_ must be non-negative"
  assert size_ >= 1, "size_ must be positive"

  background : np.ndarray = rng_.normal(
    bg_mu_,
    bg_sigma_,
    size = ( size_, size_ ),
  ).astype( np.float32 )

  assert background.shape == ( size_, size_ ), "invalid background shape"

  return background
# ==============================================================================
def finalize_image(
  background_ : np.ndarray,
  structures_ : np.ndarray,
  filter_sigma_ : float = DEFAULT_FILTER_SIGMA,
) -> np.ndarray:

  """
  Merge structures into the background, smooth, and convert to 8 bit.

  The merge uses the pixel-wise maximum so each structure keeps a uniform
  plateau. The Gaussian filter then smooths every edge and the background.

  Args:
    background_ (np.ndarray): float background (H, W).
    structures_ (np.ndarray): float structure layer (H, W), 0 = empty.
    filter_sigma_ (float): Gaussian sigma in pixels (> 0).

  Returns:
    np.ndarray: uint8 image (H, W).

  Raises:
    AssertionError: If shapes differ or filter_sigma_ <= 0.
  """

  assert background_.shape == structures_.shape, "layer shape mismatch"
  assert filter_sigma_ > 0.0, "filter_sigma_ must be positive"

  merged : np.ndarray = np.maximum( background_, structures_ )
  smoothed : np.ndarray = gaussian_filter( merged, sigma = filter_sigma_ )
  image : np.ndarray = np.clip( np.rint( smoothed ), 0, 255 ).astype( np.uint8 )

  assert image.dtype == np.uint8, "output must be 8 bit"
  assert image.shape == background_.shape, "shape changed during filtering"

  return image
# ==============================================================================
def save_png(
  image_ : np.ndarray,
  path_ : Path,
  dpi_ : int = DEFAULT_DPI,
) -> Path:

  """
  Save an 8-bit grayscale image as PNG with dpi metadata.

  Args:
    image_ (np.ndarray): uint8 image (H, W).
    path_ (Path): Destination file path.
    dpi_ (int): Resolution written to the PNG metadata (> 0).

  Returns:
    Path: The written path.

  Raises:
    AssertionError: If image_ is not 2-D uint8 or dpi_ <= 0.
  """

  assert image_.ndim == 2 and image_.dtype == np.uint8, "need 2-D uint8"
  assert dpi_ > 0, "dpi_ must be positive"

  path_.parent.mkdir( parents = True, exist_ok = True )
  Image.fromarray( image_, mode = "L" ).save( path_, dpi = ( dpi_, dpi_ ) )

  assert path_.is_file(), "PNG was not written"

  return path_
# ==============================================================================
def parse_common_args(
  description_ : str,
  default_out_name_ : str,
  default_filter_sigma_ : float = DEFAULT_FILTER_SIGMA,
) -> argparse.Namespace:

  """Parse the command line options shared by all generators."""

  parser : argparse.ArgumentParser = argparse.ArgumentParser(
    description = description_
  )
  parser.add_argument( "--n-images", type = int, default = DEFAULT_N_IMAGES )
  parser.add_argument( "--seed", type = int, default = DEFAULT_SEED )
  parser.add_argument( "--size", type = int, default = IMAGE_SIZE )
  parser.add_argument( "--dpi", type = int, default = DEFAULT_DPI )
  parser.add_argument( "--bg-mu", type = float, default = DEFAULT_BG_MU )
  parser.add_argument( "--bg-sigma", type = float, default = DEFAULT_BG_SIGMA )
  parser.add_argument(
    "--filter-sigma",
    type = float,
    default = default_filter_sigma_,
  )
  parser.add_argument(
    "--out-dir",
    type = Path,
    default = SYNTHETIC_DIR / default_out_name_,
  )

  args : argparse.Namespace = parser.parse_args( )

  assert args.n_images >= 1, "--n-images must be >= 1"

  return args
# ==============================================================================
def generate_series(
  draw_fn_ : Callable[ [ np.random.Generator, int ], np.ndarray ],
  args_ : argparse.Namespace,
  prefix_ : str,
) -> list:

  """
  Generate and save a series of images.

  Args:
    draw_fn_ (Callable): ( rng, size ) -> float structure layer (size, size).
    args_ (argparse.Namespace): Output of parse_common_args.
    prefix_ (str): File name prefix.

  Returns:
    list: Paths of the written PNG files.
  """

  assert callable( draw_fn_ ), "draw_fn_ must be callable"

  Logger.configure( name_ = prefix_ )
  log = Logger.get_logger( )

  paths : list = []

  for index in range( args_.n_images ):
    rng : np.random.Generator = np.random.default_rng( args_.seed + index )
    background : np.ndarray = create_background(
      rng,
      args_.bg_mu,
      args_.bg_sigma,
      args_.size,
    )
    structures : np.ndarray = draw_fn_( rng, args_.size )
    image : np.ndarray = finalize_image(
      background,
      structures,
      args_.filter_sigma,
    )
    path : Path = save_png(
      image,
      args_.out_dir / f"{prefix_}_{index:03d}.png",
      args_.dpi,
    )
    log.info( f"Saved {path}" )
    paths.append( path )

  assert len( paths ) == args_.n_images, "image count mismatch"

  return paths
