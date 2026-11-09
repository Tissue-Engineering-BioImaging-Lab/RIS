"""Synthetic images of isolated uniform spots for energy testing."""

import numpy as np

from synthetic_common import (
  generate_series,
  parse_common_args,
)

N_SPOTS : int = 60
INTENSITY_MU : float = 180.0
INTENSITY_SIGMA : float = 30.0
RADIUS_MU : float = 12.0
RADIUS_SIGMA : float = 4.0
MIN_RADIUS : float = 3.0
ELLIPSE_FRACTION : float = 0.5
MIN_AXIS_RATIO : float = 0.4
# ==============================================================================
def draw_spots(
  rng_ : np.random.Generator,
  size_ : int = 1024,
  n_spots_ : int = N_SPOTS,
  intensity_mu_ : float = INTENSITY_MU,
  intensity_sigma_ : float = INTENSITY_SIGMA,
  radius_mu_ : float = RADIUS_MU,
  radius_sigma_ : float = RADIUS_SIGMA,
  ellipse_fraction_ : float = ELLIPSE_FRACTION,
) -> np.ndarray:

  """
  Draw circular and elliptical spots with uniform inner intensity.

  Centres are uniformly distributed over the image. Per-spot intensity and
  semi-major radius follow Gaussian distributions. A fraction of the spots
  is elliptical with random axis ratio and orientation.

  Args:
    rng_ (np.random.Generator): Seeded random generator.
    size_ (int): Side length in pixels.
    n_spots_ (int): Number of spots (>= 0).
    intensity_mu_ (float): Mean spot intensity.
    intensity_sigma_ (float): Spot intensity standard deviation (>= 0).
    radius_mu_ (float): Mean semi-major radius in pixels.
    radius_sigma_ (float): Radius standard deviation (>= 0).
    ellipse_fraction_ (float): Probability that a spot is elliptical [0, 1].

  Returns:
    np.ndarray: float32 layer (size_, size_), 0 where empty.

  Raises:
    AssertionError: If an argument is out of range.
  """

  assert n_spots_ >= 0, "n_spots_ must be non-negative"
  assert 0.0 <= ellipse_fraction_ <= 1.0, "ellipse_fraction_ outside [0, 1]"
  assert intensity_sigma_ >= 0.0 and radius_sigma_ >= 0.0, "negative sigma"

  layer : np.ndarray = np.zeros( ( size_, size_ ), dtype = np.float32 )
  rows : np.ndarray
  cols : np.ndarray
  rows, cols = np.mgrid[ 0:size_, 0:size_ ]

  for _ in range( n_spots_ ):
    centre_r : float = rng_.uniform( 0.0, size_ )
    centre_c : float = rng_.uniform( 0.0, size_ )
    intensity : float = float(
      np.clip( rng_.normal( intensity_mu_, intensity_sigma_ ), 1.0, 255.0 )
    )
    major : float = max( MIN_RADIUS, rng_.normal( radius_mu_, radius_sigma_ ) )
    is_ellipse : bool = rng_.uniform( ) < ellipse_fraction_
    minor : float = major
    if is_ellipse:
      minor = major * rng_.uniform( MIN_AXIS_RATIO, 0.9 )
    angle : float = rng_.uniform( 0.0, np.pi )

    r0 : int = max( 0, int( centre_r - major - 1 ) )
    r1 : int = min( size_, int( centre_r + major + 2 ) )
    c0 : int = max( 0, int( centre_c - major - 1 ) )
    c1 : int = min( size_, int( centre_c + major + 2 ) )

    dr : np.ndarray = rows[ r0:r1, c0:c1 ] - centre_r
    dc : np.ndarray = cols[ r0:r1, c0:c1 ] - centre_c
    u : np.ndarray = dc * np.cos( angle ) + dr * np.sin( angle )
    v : np.ndarray = -dc * np.sin( angle ) + dr * np.cos( angle )
    inside : np.ndarray = ( u / major ) ** 2 + ( v / minor ) ** 2 <= 1.0

    window : np.ndarray = layer[ r0:r1, c0:c1 ]
    window[ inside ] = np.maximum( window[ inside ], intensity )

  assert layer.min( ) >= 0.0 and layer.max( ) <= 255.0, "layer out of range"

  return layer
# ==============================================================================
if __name__ == "__main__":
  args = parse_common_args(
    "Generate synthetic spot images (energy).",
    "energy_spots",
  )
  generate_series( draw_spots, args, "energy_spots" )
