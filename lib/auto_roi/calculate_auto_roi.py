
import os as os
import lib as lib
from lib.log import Logger
from pathlib import Path
from json import dump
from numpy import (
  integer,
  std,
  issubdtype,
  uint8,
  float32,
  arange
)
from os.path import (
  join,
  dirname,
  basename,
  isdir,
)
from skimage.util import view_as_windows 

# ==============================================================================
DEFEAULT_NOISE_SD = 0.2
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

  if not issubdtype( image_.dtype, integer ):
    raise AssertionError(
      "This method only accept graylevel images."
    )
  assert image_.dtype == uint8, "Image must be an 8-bit image."
  # - Assert Create results folder


  output_folder_ = dirname( output_filename_ )
  filename = os.path.splitext( basename( output_filename_ ) )[0]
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
  jump_step = float( arg_.get( "jump_step", 0.02 ) )
  num_samples = int( arg_.get( "number_samples", 5 ) )
  imaging_mode = str( arg_.get( "mode", "fluorescent" ) )
  rank = str( arg_.get("rank", "lowest" ) ).lower()
  # ============================================================================
  # == Select the criteria
  hashmap_arg_to_function = {
    # "glcm-homogenity" : calculate_glcm_homogenity,
    # "glcm-energy" : calculate_glcm_energy,
    # "glcm-entropy" : calculate_glcm_entropy,
    # "glcm-contrast" :  calculate_glcm_contrast,
    "signal-energy" : lib.auto_roi.calculate_image_energy,
    "signal-entropy" : lib.auto_roi.calculate_image_entropy,
    "signal-snr" : lib.auto_roi.calculate_image_snr,
    "classic-contrast" : lib.auto_roi.calculate_contrast_classic,
    # ** In case you forget again the classical constrast is the variance.
    # ** You keep forgeting that the variance is not being represented here,
    # ** but it is in the contrast.
    # ** And the energy is the mean of the power of the total signal.
  }
  criteria_function = hashmap_arg_to_function.get(
    criteria_metric,
    lib.auto_roi.calculate_contrast_classic
  )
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
  auto_rois = { }
  rows = arange(0, windows.shape[0], jump_step_x)
  cols = arange(0, windows.shape[1], jump_step_y)
  for row in rows:
    for col in cols:
      window_roi = windows[ row, col ]
      # ! THIS SHOULD BE THE SNR FILTER, ATM IT IS A SHORCUT                   !
      # ! WHY AM I USING A SHORTCUT ? CONFOCAL FLUORESCENCE MICROSCOPY USUALLY !
      # ! HAS SNR AROUND 10 TO 20 dB, WHICH IS CONSIDERED AN AVERAGE QUALITY   !
      # ! IMAGE. THE IMAGES FROM OUR DATABASE SHOWS CONSISTENTLY SNR OF !-2 dB !
      # ! THAT IS 1 MILLIONTH TIME LOWER COMPARED WITH THE AVERAGE QUALITY(BCS)!
      # ! THAT IS REPORTED IN THE LITERATURE WITH THE SAME. THUS BY USING      !
      # ! JUST THE STDEV I BYPASS THE LIMITATION OF THE DATA THAT WAS AVAILABLE!
      if ( std( window_roi, ddof=0, dtype=float32 ) < DEFEAULT_NOISE_SD ): continue
      criteria = criteria_function( window_roi )
      auto_rois[ ( row, col ) ] = [ criteria, window_roi ]
  auto_rois = lib.auto_roi.remove_correlated_roi( auto_rois, rank, num_samples )
  # ============================================================================
  # == Analyze the results
  lib.auto_roi.analyze_auto_roi(
    auto_rois,
    criteria_metric,
    window_scale,
    csv_output_filename_
  )

  # ============================================================================
  # == Plot and Save the ROIs
  lib.auto_roi.plot_rois_location(
    image_ = image_ ,
    optimal_windows_ = auto_rois ,
    window_size_x_ = window_size_x ,
    criteria_metric_ = criteria_metric ,
    output_filename_ = final_output_filename_,
    window_scale_ = window_scale
  )
  lib.image_process.save_segmented_masks(
    auto_rois,
    criteria_metric,
    roi_output_filename_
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
  with open( f"{final_output_filename_}_{criteria_metric}_{str(window_scale).replace(".","-")}_{jump_step}.json", "w") as file:
    dump( metadata, file, indent=2 )
  lib.misc.generate_pdf( metadata, f"{final_output_filename_}.pdf" )

  return auto_rois
# ==============================================================================
