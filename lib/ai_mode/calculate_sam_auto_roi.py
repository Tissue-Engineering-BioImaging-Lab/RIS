
import os as os
import lib as lib
from lib.log import Logger
from lib.constants import Parameter_Constants
from pathlib import Path
from numpy import issubdtype, integer, uint8
from os.path import (
  join,
  dirname,
  basename,
  isdir,
)
from lib.ai_mode.load_segmentation_model import (
  load_segmentation_model,
  DEFAULT_MODEL_TYPE,
  DEFAULT_SEGMENTATION_MODE,
)
from lib.ai_mode.segment_image import segment_image
from lib.ai_mode.calculate_segment_centroids import (
  calculate_segment_centroids,
  DEFAULT_MIN_AREA,
)
from lib.ai_mode.calculate_roi_from_centroid import calculate_roi_from_centroid
from lib.ai_mode.fill_remaining_rois import fill_remaining_rois

# ==============================================================================
def _worst_ranked_keys_first( rois_, rank_ ):
  '''
  Orders rois_'s keys worst-scoring first, for the grid-fallback relaxation
  loop to decide which segmentation pick to drop first when it needs to
  free up geometric room. "worst" mirrors remove_correlated_roi's own
  notion of best: rank="highest" keeps the highest scores, so its worst
  survivor is the lowest-scoring one (ascending order); rank="lowest" is
  the mirror image. "random" has no score-based notion of worst, so
  dict insertion order is used as-is - any pick is as good to drop as any
  other.
  '''
  if rank_ not in ( "highest", "lowest" ):
    return list( rois_.keys() )

  ordered_items = sorted(
    rois_.items(),
    key = lambda item: item[1][0],
    reverse = ( rank_ == "lowest" ),
  )
  return [ key for key, _value in ordered_items ]
# ==============================================================================
# ! Mirrors lib/auto_roi/calculate_auto_roi.py. Candidate windows come from
# ! image segmentation instead of a raster grid; everything from the noise
# ! filter onward is a straight call into lib.auto_roi, unmodified. If
# ! segmentation surfaces fewer non-overlapping candidates than requested,
# ! fill_remaining_rois tops up the remainder from the classic sliding-
# ! window grid so the caller still gets number_samples ROIs back.
# ==============================================================================
def calculate_sam_auto_roi( image_, arg_, output_filename_ ):
  log = Logger.get_logger( )
  log.debug("Entering calculate_sam_auto_roi")

  # - Assert Image_ type and bit size

  if not issubdtype( image_.dtype, integer ):
    raise AssertionError(
      "This method only accept graylevel images."
    )
  assert image_.dtype == uint8, "Image must be an 8-bit image."

  # - Assert Create results folder

  output_folder_ = dirname( output_filename_ )
  filename = os.path.splitext( basename( output_filename_ ) )[0]
  file_tag = Parameter_Constants.RIS_FILE_TAG_AI
  final_output_filename_ = os.path.splitext(join( output_folder_, filename ))[0]
  csv_directory = join( output_folder_, 'csv' )
  csv_output_filename_ = os.path.splitext( join( csv_directory, filename ) )[0]
  rois_directory = join( output_folder_, 'rois' )
  roi_output_filename_ = os.path.splitext( join( rois_directory, filename ) )[0]

  Path( output_folder_ ).mkdir( parents=True, exist_ok=True )
  Path( rois_directory ).mkdir( parents=True, exist_ok=True )
  Path( csv_directory ).mkdir( parents=True, exist_ok=True )

  assert isdir( output_folder_ ), "unable to create results folder."

  # ============================================================================
  # == Parse arg_ to get each parameter
  criteria_metric = str( arg_.get( "criteria", "classic-contrast" ) )
  window_scale = float( arg_.get( "window_scale", 0.3 ) )
  jump_step_arg = float( arg_.get( "jump_step", 0.02 ) )
  num_samples = int( arg_.get( "number_samples", 5 ) )
  imaging_mode = str( arg_.get( "mode", "fluorescent" ) )
  rank = str( arg_.get( "rank", "lowest" ) ).lower()
  tile_shape = arg_.get( "tile_shape", None )
  halo = arg_.get( "halo", None )
  device = arg_.get( "device", None )

  # ============================================================================
  # == Select the criteria - shared with calculate_auto_roi, not re-typed here
  criteria_function = lib.auto_roi.get_criteria_function( criteria_metric )

  # ============================================================================
  # == Segment the image and turn surviving instances into candidate windows
  window_size, jump_step = lib.auto_roi.calculate_window_shape( image_, window_scale, jump_step_arg )
  window_size_x, window_size_y = window_size[ 0 ], window_size[ 1 ]

  predictor, segmenter = load_segmentation_model(
    device_ = device,
    is_tiled_ = tile_shape is not None,
  )
  instance_labels = segment_image(
    image_,
    predictor,
    segmenter,
    tile_shape_ = tile_shape,
    halo_ = halo,
  )
  centroids = calculate_segment_centroids( instance_labels )

  segmentation_candidates = { }
  for centroid in centroids:
    row, col = calculate_roi_from_centroid( centroid, window_size, image_.shape )

    if ( row, col ) in segmentation_candidates:
      log.debug(f"Centroid {centroid} collided with an existing candidate at ({row}, {col}), skipping")
      continue

    window_roi = image_[ row : row + window_size_x, col : col + window_size_y ]

    if not lib.auto_roi.is_window_above_noise_floor( window_roi ): continue

    criteria = criteria_function( window_roi )
    segmentation_candidates[ ( row, col ) ] = [ criteria, window_roi ]

  auto_rois = (
    lib.auto_roi.remove_correlated_roi( segmentation_candidates, rank, num_samples )
    if segmentation_candidates else { }
  )
  rois_from_segmentation = len( auto_rois )

  # ============================================================================
  # == Guarantee the requested ROI count: top up any shortfall from the
  # == classic sliding-window grid, excluding areas already covered above.
  # ==
  # == A segmentation-chosen ROI's exclusion zone (lib.auto_roi.intercept's
  # == radius*sqrt(2) around its top-left corner) can itself block off
  # == enough of the image that a single top-up pass still falls short -
  # == measured directly: 63 segmented instances collapsing to only 3
  # == non-overlapping picks, whose exclusion zones left too little room
  # == for a 2-ROI top-up to find more than 1. If that happens, relax
  # == (drop) the worst-ranked segmentation pick to free its exclusion
  # == zone and retry. In the limit of dropping every segmentation pick
  # == this reduces to exactly the grid search classic mode itself runs,
  # == so AI-mode can never do worse than classic's own best-effort fill.
  drop_order = _worst_ranked_keys_first( auto_rois, rank )
  rois_from_grid_fallback = 0

  while len( auto_rois ) < num_samples:
    needed = num_samples - len( auto_rois )
    new_rois = fill_remaining_rois(
      image_,
      auto_rois,
      window_size,
      jump_step,
      criteria_function,
      rank,
      needed,
    )

    if len( auto_rois ) + len( new_rois ) >= num_samples or not drop_order:
      rois_from_grid_fallback = len( new_rois )
      auto_rois = auto_rois | new_rois
      break

    worst_key = drop_order.pop( 0 )
    del auto_rois[ worst_key ]
    rois_from_segmentation -= 1

  assert len( auto_rois ) > 0, "No candidate ROI survived segmentation, noise filtering, or grid fallback."

  # ============================================================================
  # == Analyze the results
  lib.auto_roi.analyze_auto_roi(
    auto_rois,
    criteria_metric,
    window_scale,
    csv_output_filename_,
    file_tag
  )

  # ============================================================================
  # == Plot and Save the ROIs
  lib.auto_roi.plot_rois_location(
    image_ = image_ ,
    optimal_windows_ = auto_rois ,
    window_size_x_ = window_size_x ,
    criteria_metric_ = criteria_metric ,
    output_filename_ = final_output_filename_,
    window_scale_ = window_scale,
    file_tag_ = file_tag
  )
  lib.image_process.save_segmented_masks(
    auto_rois,
    criteria_metric,
    roi_output_filename_,
    file_tag
  )

  # ============================================================================
  # == Save metadata and generate human readable report
  metadata = {
    'input-image': {
      'original-filename': f'{filename}',
      'original-resolution': {
        'width': f"{image_.shape[0]:d} px",
        'height': f"{image_.shape[1]:d} px"
      },
      'imaging-mode': f"{imaging_mode}",
      'criteria-metric': f"{criteria_metric}",
      'rank': f"{rank}",
      'window-scale': f"{window_scale}",
      'number-samples': f"{num_samples}",
      'segmentation-model-type': f"{DEFAULT_MODEL_TYPE}",
      'segmentation-mode': f"{DEFAULT_SEGMENTATION_MODE}",
      'min-segment-area': f"{DEFAULT_MIN_AREA}",
      'segments-found': f"{int(instance_labels.max())}",
      'centroids-survived-min-area': f"{len(centroids)}",
      'rois-from-segmentation': f"{rois_from_segmentation}",
      'rois-from-grid-fallback': f"{rois_from_grid_fallback}",
    }
  }
  for index, (key, value) in enumerate( auto_rois.items() ):
    metadata = metadata | {
      f"roi #{index}" : {
        "roi-coordinates": f"{(int(key[0]), int(key[1]))}",
        "roi-criteria": f"{value[0]:.2f}",
        'roi-resolution': {
          'width': f"{window_size_x:d} px",
          'height': f"{window_size_x:d} px"
        }
      }
    }
  lib.misc.save_roi_metadata(
    metadata,
    f"{final_output_filename_}_{criteria_metric}_{str(window_scale).replace(".","-")}_{file_tag}.json",
    f"{final_output_filename_}_{file_tag}.csv",
    f"{final_output_filename_}_{file_tag}.pdf",
  )

  return auto_rois
# ==============================================================================
