
import os as os
import lib as lib
from lib.log import Logger
from pathlib import Path
from json import dump
from numpy import (
  integer,
  issubdtype,
  uint8,
  float32,
  int64,
  arange,
  argwhere,
  cumsum,
  maximum,
  sqrt,
  zeros,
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
def _windowed_noise_floor_mask(
    image_,
    rows_,
    cols_,
    window_size_x_,
    window_size_y_,
    noise_floor_,
  ):
  """
  Vectorized population-std noise prefilter for every (row, col) window
  start in rows_ x cols_.

  Replaces calling numpy.std() once per candidate window (a python-level
  loop over R*C windows, each an O(window_size_x_*window_size_y_)
  reduction, with heavy re-work between overlapping windows) with a
  summed-area table (integral image) built once in O(H*W), from which
  every window's sum and sum-of-squares — and therefore its std — is
  read off in O(1). Exact for uint8 input: sums stay within int64, so
  there is no float accumulation error in the summed-area table itself.

  Returns:
    ndarray[bool] of shape (len(rows_), len(cols_)): True where the
    window's std is >= noise_floor_ (i.e. would NOT have been skipped
    by the original `if std(window) < noise_floor_: continue` check).
  """
  image_i64 = image_.astype( int64 )

  sum_table = zeros(
    ( image_.shape[0] + 1, image_.shape[1] + 1 ), dtype = int64
  )
  sum_table[ 1:, 1: ] = cumsum( cumsum( image_i64, axis = 0 ), axis = 1 )

  sumsq_table = zeros(
    ( image_.shape[0] + 1, image_.shape[1] + 1 ), dtype = int64
  )
  sumsq_table[ 1:, 1: ] = cumsum(
    cumsum( image_i64 * image_i64, axis = 0 ), axis = 1
  )

  row_start, row_end = rows_, rows_ + window_size_x_
  col_start, col_end = cols_, cols_ + window_size_y_

  def _window_sums( table_ ):
    return (
      table_[ row_end[ :, None ], col_end[ None, : ] ]
      - table_[ row_start[ :, None ], col_end[ None, : ] ]
      - table_[ row_end[ :, None ], col_start[ None, : ] ]
      + table_[ row_start[ :, None ], col_start[ None, : ] ]
    )

  window_area = window_size_x_ * window_size_y_
  window_mean = _window_sums( sum_table ) / window_area
  window_variance = maximum(
    _window_sums( sumsq_table ) / window_area - window_mean ** 2,
    0.0,
  )
  window_std = sqrt( window_variance ).astype( float32 )

  return window_std >= noise_floor_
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
  final_output_filename = os.path.splitext(join( output_folder_, filename ))[0]
  csv_directory = join( output_folder_, 'csv' )
  csv_output_filename = os.path.splitext( join( csv_directory, filename ) )[0]
  rois_directory = join( output_folder_, 'rois' )
  roi_output_filename = os.path.splitext( join( rois_directory, filename ) )[0]
  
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
  rows = arange(0, windows.shape[0], jump_step_x)
  cols = arange(0, windows.shape[1], jump_step_y)

  # ! THIS SHOULD BE THE SNR FILTER, ATM IT IS A SHORCUT                     !
  # ! WHY AM I USING A SHORTCUT ? CONFOCAL FLUORESCENCE MICROSCOPY USUALLY   !
  # ! HAS SNR AROUND 10 TO 20 dB, WHICH IS CONSIDERED AN AVERAGE QUALITY     !
  # ! IMAGE. THE IMAGES FROM OUR DATABASE SHOWS CONSISTENTLY SNR OF !-2 dB   !
  # ! THAT IS 1 MILLIONTH TIME LOWER COMPARED WITH THE AVERAGE QUALITY(BCS)  !
  # ! THAT IS REPORTED IN THE LITERATURE WITH THE SAME. THUS BY USING        !
  # ! JUST THE STDEV I BYPASS THE LIMITATION OF THE DATA THAT WAS AVAILABLE  !
  passes_noise_floor = _windowed_noise_floor_mask(
    image_, rows, cols, window_size_x, window_size_y, DEFEAULT_NOISE_SD
  )

  auto_rois = { }
  for row_index, col_index in argwhere( passes_noise_floor ):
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
    csv_output_filename
  )

  # ============================================================================
  # == Plot and Save the ROIs
  lib.auto_roi.plot_rois_location(
    image_ = image_ ,
    optimal_windows_ = auto_rois ,
    window_size_x_ = window_size_x ,
    criteria_metric_ = criteria_metric ,
    output_filename_ = final_output_filename,
    window_scale_ = window_scale
  )
  lib.image_process.save_segmented_masks(
    auto_rois,
    criteria_metric,
    roi_output_filename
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
  with open( f"{final_output_filename}_{criteria_metric}_{str(window_scale).replace(".","-")}_{jump_step}.json", "w") as file:
    dump( metadata, file, indent=2 )
  lib.misc.generate_pdf( metadata, f"{final_output_filename}.pdf" )

  return auto_rois
# ==============================================================================
