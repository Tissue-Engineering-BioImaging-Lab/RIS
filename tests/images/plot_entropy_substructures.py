"""Synthetic images of macro clusters with fine substructure for entropy.

Each cluster is a mixture of small spots and short fibres.
"""

import numpy as np

from synthetic_common import (
  generate_series,
  parse_common_args,
)

N_CLUSTERS : int = 25
CLUSTER_RADIUS_MU : float = 45.0
CLUSTER_RADIUS_SIGMA : float = 15.0
MIN_CLUSTER_RADIUS : float = 15.0
BLOB_RADIUS_MU : float = 1.0
BLOB_RADIUS_SIGMA : float = 0.25
MIN_BLOB_RADIUS : float = 0.6
COUNT_REFERENCE_RADIUS : float = 1.5
FIBRE_FRACTION : float = 0.5
DENSITY_SCALE : float = 0.25
FIBRE_LENGTH_MU : float = 5.0
FIBRE_LENGTH_SIGMA : float = 1.2
MIN_FIBRE_LENGTH : float = 3.0
MIN_COMPACTION : float = 0.325
MAX_COMPACTION : float = 0.475
INTENSITY_MU : float = 235.0
INTENSITY_SIGMA : float = 10.0
GROUP_FRACTION : float = 0.5
N_GROUPS : int = 3
GROUP_SIGMA : float = 150.0
# ==============================================================================
def draw_substructures(
  rng_ : np.random.Generator,
  size_ : int = 1024,
  n_clusters_ : int = N_CLUSTERS,
  group_fraction_ : float = GROUP_FRACTION,
  fibre_fraction_ : float = FIBRE_FRACTION,
) -> np.ndarray:

  """
  Draw sparse macro clusters made of small spots and short fibres.

  Each cluster has a disk-shaped footprint. Its compaction (fraction of the
  footprint area covered by blobs) is drawn per cluster, so some clusters are
  dense and others are loose. Cluster centres are mostly uniform with a
  fraction drawn around a few group centres to create localised clustering.

  Args:
    rng_ (np.random.Generator): Seeded random generator.
    size_ (int): Side length in pixels.
    n_clusters_ (int): Number of macro clusters (>= 0).
    group_fraction_ (float): Fraction of clusters placed near group centres.
    fibre_fraction_ (float): Probability that an element is a short fibre.

  Returns:
    np.ndarray: float32 layer (size_, size_), 0 where empty.

  Raises:
    AssertionError: If an argument is out of range.
  """

  assert n_clusters_ >= 0, "n_clusters_ must be non-negative"
  assert 0.0 <= group_fraction_ <= 1.0, "group_fraction_ outside [0, 1]"
  assert 0.0 <= fibre_fraction_ <= 1.0, "fibre_fraction_ outside [0, 1]"

  layer : np.ndarray = np.zeros( ( size_, size_ ), dtype = np.float32 )
  rows : np.ndarray
  cols : np.ndarray
  rows, cols = np.mgrid[ 0:size_, 0:size_ ]
  groups : np.ndarray = rng_.uniform( 0.2 * size_, 0.8 * size_, ( N_GROUPS, 2 ) )

  for _ in range( n_clusters_ ):
    if rng_.uniform( ) < group_fraction_:
      centre : np.ndarray = np.clip(
        rng_.normal( groups[ rng_.integers( 0, N_GROUPS ) ], GROUP_SIGMA ),
        0.0,
        size_ - 1.0,
      )
    else:
      centre = rng_.uniform( 0.0, size_, 2 )

    radius : float = max(
      MIN_CLUSTER_RADIUS,
      rng_.normal( CLUSTER_RADIUS_MU, CLUSTER_RADIUS_SIGMA ),
    )
    compaction : float = rng_.uniform( MIN_COMPACTION, MAX_COMPACTION )
    blob_r : float = max(
      MIN_BLOB_RADIUS,
      rng_.normal( BLOB_RADIUS_MU, BLOB_RADIUS_SIGMA ),
    )
    n_blobs : int = max(
      1,
      int( DENSITY_SCALE * compaction * radius**2 / COUNT_REFERENCE_RADIUS**2 ),
    )

    for _ in range( n_blobs ):
      distance : float = radius * np.sqrt( rng_.uniform( ) )
      theta : float = rng_.uniform( 0.0, 2.0 * np.pi )
      blob_r_px : float = max(
        MIN_BLOB_RADIUS,
        rng_.normal( blob_r, 0.3 * blob_r ),
      )
      blob_c : float = centre[ 1 ] + distance * np.cos( theta )
      blob_row : float = centre[ 0 ] + distance * np.sin( theta )
      intensity : float = float(
        np.clip( rng_.normal( INTENSITY_MU, INTENSITY_SIGMA ), 1.0, 255.0 )
      )

      half_length : float = 0.0
      if rng_.uniform( ) < fibre_fraction_:
        half_length = 0.5 * max(
          MIN_FIBRE_LENGTH,
          rng_.normal( FIBRE_LENGTH_MU, FIBRE_LENGTH_SIGMA ),
        )
      angle : float = rng_.uniform( 0.0, np.pi )
      reach : float = blob_r_px + half_length

      r0 : int = max( 0, int( blob_row - reach - 1 ) )
      r1 : int = min( size_, int( blob_row + reach + 2 ) )
      c0 : int = max( 0, int( blob_c - reach - 1 ) )
      c1 : int = min( size_, int( blob_c + reach + 2 ) )
      if r0 >= r1 or c0 >= c1:
        continue

      dr : np.ndarray = rows[ r0:r1, c0:c1 ] - blob_row
      dc : np.ndarray = cols[ r0:r1, c0:c1 ] - blob_c
      along : np.ndarray = np.clip(
        dc * np.cos( angle ) + dr * np.sin( angle ),
        -half_length,
        half_length,
      )
      inside : np.ndarray = (
        ( dc - along * np.cos( angle ) ) ** 2
        + ( dr - along * np.sin( angle ) ) ** 2
      ) <= blob_r_px**2
      window : np.ndarray = layer[ r0:r1, c0:c1 ]
      window[ inside ] = np.maximum( window[ inside ], intensity )

  assert layer.min( ) >= 0.0 and layer.max( ) <= 255.0, "layer out of range"

  return layer
# ==============================================================================
if __name__ == "__main__":
  args = parse_common_args(
    "Generate synthetic substructure images (entropy).",
    "entropy_substructures",
  )
  generate_series( draw_substructures, args, "entropy_substructures" )
