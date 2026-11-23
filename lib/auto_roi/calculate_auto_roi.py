
import os as os
import lib as lib
import numpy as np
from lib.log import Logger
from lib.constants import Parameter_Constants
from pathlib import Path
from lib.auto_roi.window_noise_criteria import (
  DEFAULT_ROSE_FACTOR,
  calculate_window_moment_maps,
  calculate_window_rose_snr_map,
  calculate_window_std_from_moments,
)
from lib.auto_roi.calculate_contrast_classic import (
  UINT8_MAX,
  calculate_contrast_classic,
)
from lib.auto_roi.calculate_image_energy import calculate_image_energy
from lib.auto_roi.calculate_image_entropy import calculate_image_entropy
from lib.auto_roi.calculate_window_entropy_map import (
  calculate_window_entropy_map,
)
from skimage.util import view_as_windows

# ==============================================================================
# ! REFACTOR ME AS A CLASS PRETTY PLEASE                                       !
# ! calculate_auto_roi is the constructor                                      !
# ! results_to_csv is a separate method                                        !
# ! assertions and directory creation should be a separate method              !
# ! read parameters should be a in the constructor as well                     !
# ! analyze_auto_roi should be the delagation of print                         !
# ! hashmap_arg_to_function and main loop should be in the main method         !
# ==============================================================================
def calculate_auto_roi(	image_,	arg_,	output_filename_ ):
  
  log = Logger.get_logger( )
  log.debug("Entering calculate_auto_roi")
  
  # - Assert Image_ type and bit size

  if not np.issubdtype( image_.dtype, np.integer ):
    raise AssertionError(
      "This method only accept graylevel images."
    )
  assert image_.dtype == np.uint8, "Image must be an 8-bit image."
  # - Assert Create results folder


  output_folder_ = os.path.dirname( output_filename_ )
  filename = os.path.splitext(
    os.path.basename( output_filename_ ) 
  )[0]
  file_tag = Parameter_Constants.RIS_FILE_TAG_CLASSIC
  final_output_filename = os.path.splitext(
    os.path.join( output_folder_, filename )
  )[0]
  csv_directory = os.path.join( output_folder_, 'csv' )
  csv_output_filename = os.path.splitext(
    os.path.join( csv_directory, filename )
  )[0]
  rois_directory = os.path.join( output_folder_, 'rois' )
  roi_output_filename = os.path.splitext(
    os.path.join( rois_directory, filename )
  )[0]
  
  Path( output_folder_ ).mkdir( parents=True, exist_ok=True )
  Path( rois_directory ).mkdir( parents=True, exist_ok=True )
  Path( csv_directory ).mkdir( parents=True, exist_ok=True )
  
  assert os.path.isdir( output_folder_ ), "unable to create results folder."

  # ============================================================================
  # == Parse arg_ to get each parameter
  criteria_metric = str( arg_.get( "criteria", "classic-contrast" ) )
  window_scale = float( arg_.get( "window_scale", 0.3 ) )
  jump_step = float( arg_.get( "jump_step", 0.02 ) )
  num_samples = int( arg_.get( "number_samples", 5 ) )
  imaging_mode = str( arg_.get( "mode", "fluorescent" ) )
  rank = str( arg_.get("rank", "lowest" ) ).lower()
  rose_factor = float( arg_.get( "rose_factor", DEFAULT_ROSE_FACTOR ) )
  # ============================================================================
  # == Select the criteria - shared with lib.ai_mode via get_criteria_function,
  # == so both engines score candidate windows with the exact same mapping.
  criteria_function = lib.auto_roi.get_criteria_function( criteria_metric )
  # ============================================================================
  # == Calculate optimal Window Size
  # ! In case we find out a way to calculate the best optimal window size.
  # ! Filter by SIFT or ORB points
  window_size, jump_step = lib.auto_roi.calculate_window_shape( image_, window_scale, jump_step )
  window_size_x, window_size_y = window_size[ 0 ], window_size[ 1 ]
  jump_step_x, jump_step_y = jump_step[ 0 ], jump_step[ 1 ]
  # ============================================================================
  # == Compute the optimal windows
  windows = view_as_windows( image_, ( window_size_x, window_size_y ) )
  rows = np.arange(0, windows.shape[0], jump_step_x)
  cols = np.arange(0, windows.shape[1], jump_step_y)

  # == Rose criterion prefilter: keep windows whose mean exceeds rose_factor
  # == times the estimated noise sigma ( SNR = mean / sigma >= rose_factor ).
  window_mean, window_mean_square = calculate_window_moment_maps(
    image_, rows, cols, window_size_x, window_size_y
  )
  window_std = calculate_window_std_from_moments(
    window_mean, window_mean_square
  )
  window_rose_snr = calculate_window_rose_snr_map( image_, window_mean )
  passes_noise_floor = window_rose_snr >= rose_factor
  del window_rose_snr

  # ! Candidates live in flat arrays. Only the selected ROIs are turned into
  # ! the { ( row, col ) : [ criteria, window ] } dictionary, so memory and
  # ! time no longer grow with one Python object per candidate window.
  candidate_index = np.argwhere( passes_noise_floor )
  candidate_rows = rows[ candidate_index[ :, 0 ] ]
  candidate_cols = cols[ candidate_index[ :, 1 ] ]

  if rank == "random":
    candidate_scores = np.zeros( len( candidate_rows ), dtype = np.float32 )

  elif criteria_function is calculate_contrast_classic:
    # ! std/255 for every window, read from the map that was already built
    # ! for the noise floor: no per-window Python loop.
    candidate_scores = window_std[ passes_noise_floor ] / np.float32( UINT8_MAX )

  elif criteria_function is calculate_image_energy:
    # ! mean(x^2)/255^2 from the same summed-area tables as the std map.
    candidate_scores = (
      window_mean_square[ passes_noise_floor ] / ( UINT8_MAX ** 2 )
    )

  elif criteria_function is calculate_image_entropy:
    # ! sliding histogram over the row bands, only for bands that hold a
    # ! candidate window.
    candidate_scores = calculate_window_entropy_map(
      image_,
      rows,
      cols,
      window_size_x,
      window_size_y,
      passes_noise_floor,
    )[ passes_noise_floor ]

  else:
    candidate_scores = np.fromiter(
      (
        criteria_function( windows[ row, col ] )
        for row, col in zip( candidate_rows, candidate_cols )
      ),
      dtype = np.float64,
      count = len( candidate_rows ),
    )

  del window_std, window_mean, window_mean_square
  del passes_noise_floor, candidate_index

  selected_indices = lib.auto_roi.select_uncorrelated_indices(
    candidate_rows,
    candidate_cols,
    candidate_scores,
    rank,
    num_samples,
    window_size_x,
  )

  auto_rois = { }
  for selected_index in selected_indices:
    row = candidate_rows[ selected_index ]
    col = candidate_cols[ selected_index ]
    window_roi = windows[ row, col ]
    auto_rois[ ( row, col ) ] = [ criteria_function( window_roi ), window_roi ]

  # ============================================================================
  # == Analyze the results
  lib.auto_roi.analyze_auto_roi(
    auto_rois,
    criteria_metric,
    window_scale,
    csv_output_filename,
    file_tag
  )

  # ============================================================================
  # == Plot and Save the ROIs
  lib.auto_roi.plot_rois_location(
    image_ = image_ ,
    optimal_windows_ = auto_rois ,
    window_size_x_ = window_size_x ,
    criteria_metric_ = criteria_metric ,
    output_filename_ = final_output_filename,
    window_scale_ = window_scale,
    file_tag_ = file_tag
  )
  lib.image_process.save_segmented_masks(
    auto_rois,
    criteria_metric,
    roi_output_filename,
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
      'overlap-centrality': f"{jump_step}",
      'window-scale': f"{window_scale}",
      'number-samples': f"{num_samples}",
      'rose-factor': f"{rose_factor}",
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
    f"{final_output_filename}_{criteria_metric}_{str(window_scale).replace(".","-")}_{jump_step}_{file_tag}.json",
    f"{final_output_filename}_{file_tag}.csv",
    f"{final_output_filename}_{file_tag}.pdf",
  )

  return auto_rois
# ==============================================================================
