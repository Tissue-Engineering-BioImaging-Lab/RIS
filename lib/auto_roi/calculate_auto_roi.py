
import os as os
import lib as lib
import numpy as np
from lib.log import Logger
from lib.constants import Parameter_Constants
from pathlib import Path
from lib.auto_roi.window_noise_criteria import window_noise_criteria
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

  # ! THIS SHOULD BE THE SNR FILTER, ATM IT IS A SHORCUT                     !
  # ! WHY AM I USING A SHORTCUT ? CONFOCAL FLUORESCENCE MICROSCOPY USUALLY   !
  # ! HAS SNR AROUND 10 TO 20 dB, WHICH IS CONSIDERED AN AVERAGE QUALITY     !
  # ! IMAGE. THE IMAGES FROM OUR DATABASE SHOWS CONSISTENTLY SNR OF !-2 dB   !
  # ! THAT IS 1 MILLIONTH TIME LOWER COMPARED WITH THE AVERAGE QUALITY(BCS)  !
  # ! THAT IS REPORTED IN THE LITERATURE WITH THE SAME. THUS BY USING        !
  # ! JUST THE STDEV I BYPASS THE LIMITATION OF THE DATA THAT WAS AVAILABLE  !
  passes_noise_floor = window_noise_criteria(
    image_, rows, cols, window_size_x, window_size_y
  )

  auto_rois = { }
  for row_index, col_index in np.argwhere( passes_noise_floor ):
    row, col = rows[ row_index ], cols[ col_index ]
    window_roi = windows[ row, col ]
    criteria = criteria_function( window_roi )
    auto_rois[ ( row, col ) ] = [ criteria, window_roi ]

  auto_rois = lib.auto_roi.remove_correlated_roi( auto_rois, rank, num_samples )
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
