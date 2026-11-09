"""Synthetic images of fibre-like structures for contrast testing."""

import numpy as np
from PIL import Image, ImageDraw

from synthetic_common import (
  generate_series,
  parse_common_args,
)

N_FIBRES : int = 40
INTENSITY_MU : float = 180.0
INTENSITY_SIGMA : float = 50.0
MIN_INTENSITY : float = 40.0
LENGTH_MU : float = 220.0
LENGTH_SIGMA : float = 50.0
THICKNESS_MU : float = 3.0
THICKNESS_SIGMA : float = 1.0
N_CLUSTERS : int = 3
CLUSTER_SIGMA : float = 120.0
STEP_PX : float = 8.0
CURVATURE_STD : float = 0.08
FILTER_SIGMA : float = 2.0
# ==============================================================================
def draw_fibres(
  rng_ : np.random.Generator,
  size_ : int = 1024,
  n_fibres_ : int = N_FIBRES,
  intensity_mu_ : float = INTENSITY_MU,
  intensity_sigma_ : float = INTENSITY_SIGMA,
  length_mu_ : float = LENGTH_MU,
  length_sigma_ : float = LENGTH_SIGMA,
  thickness_mu_ : float = THICKNESS_MU,
  thickness_sigma_ : float = THICKNESS_SIGMA,
  n_clusters_ : int = N_CLUSTERS,
  cluster_sigma_ : float = CLUSTER_SIGMA,
) -> np.ndarray:

  """
  Draw thin, long fibres with uniform per-fibre intensity.

  Per-fibre thickness (rounded to whole pixels), length and intensity follow
  Gaussian distributions.

  Fibre start points are Gaussian distributed around a few cluster centres,
  which produces localised clusters with little overlap. Each fibre is a
  slightly curved polyline whose thickness is much smaller than its length.
  The edge softening is left to the Gaussian filter in finalize_image, whose
  window is larger than the thickness so the cross-section is not abrupt.

  Args:
    rng_ (np.random.Generator): Seeded random generator.
    size_ (int): Side length in pixels.
    n_fibres_ (int): Number of fibres (>= 0).
    intensity_mu_ (float): Mean fibre intensity.
    intensity_sigma_ (float): Fibre intensity standard deviation (>= 0).
    length_mu_ (float): Mean fibre length in pixels.
    length_sigma_ (float): Fibre length standard deviation (>= 0).
    thickness_mu_ (float): Mean fibre thickness in pixels (>= 1).
    thickness_sigma_ (float): Thickness standard deviation (>= 0).
    n_clusters_ (int): Number of cluster centres (>= 1).
    cluster_sigma_ (float): Spread of start points around a centre.

  Returns:
    np.ndarray: float32 layer (size_, size_), 0 where empty.

  Raises:
    AssertionError: If an argument is out of range or thickness >= length.
  """

  assert n_fibres_ >= 0, "n_fibres_ must be non-negative"
  assert thickness_mu_ >= 1.0, "thickness_mu_ must be at least 1"
  assert thickness_sigma_ >= 0.0, "thickness_sigma_ must be non-negative"
  assert n_clusters_ >= 1, "n_clusters_ must be at least 1"
  assert thickness_mu_ * 10 <= length_mu_, "thickness must be << length"

  layer : np.ndarray = np.zeros( ( size_, size_ ), dtype = np.float32 )
  centres : np.ndarray = rng_.uniform( 0.2 * size_, 0.8 * size_, (n_clusters_, 2) )

  for _ in range( n_fibres_ ):
    centre : np.ndarray = centres[ rng_.integers( 0, n_clusters_ ) ]
    start : np.ndarray = np.clip(
      rng_.normal( centre, cluster_sigma_ ),
      0.0,
      size_ - 1.0,
    )
    thickness : int = max(
      1,
      int( np.rint( rng_.normal( thickness_mu_, thickness_sigma_ ) ) ),
    )
    length : float = max(
      10.0 * thickness,
      rng_.normal( length_mu_, length_sigma_ ),
    )
    intensity : float = float(
      np.clip(
        rng_.normal( intensity_mu_, intensity_sigma_ ),
        MIN_INTENSITY,
        255.0,
      )
    )
    heading : float = rng_.uniform( 0.0, 2.0 * np.pi )

    points : list = [ ( float( start[ 1 ] ), float( start[ 0 ] ) ) ]
    travelled : float = 0.0
    while travelled < length:
      heading += rng_.normal( 0.0, CURVATURE_STD )
      x : float = points[ -1 ][ 0 ] + STEP_PX * np.cos( heading )
      y : float = points[ -1 ][ 1 ] + STEP_PX * np.sin( heading )
      points.append( ( x, y ) )
      travelled += STEP_PX

    mask_image : Image.Image = Image.new( "L", ( size_, size_ ), 0 )
    ImageDraw.Draw( mask_image ).line(
      points,
      fill = 255,
      width = thickness,
      joint = "curve",
    )
    mask : np.ndarray = np.asarray( mask_image ) > 0
    layer[ mask ] = np.maximum( layer[ mask ], intensity )

  assert layer.min( ) >= 0.0 and layer.max( ) <= 255.0, "layer out of range"

  return layer
# ==============================================================================
if __name__ == "__main__":
  args = parse_common_args(
    "Generate synthetic fibre images (contrast).",
    "contrast_fibres",
    FILTER_SIGMA,
  )
  generate_series( draw_fibres, args, "contrast_fibres" )
