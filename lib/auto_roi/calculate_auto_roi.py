
import os as os
import lib as lib
import numpy as np
import json as json
import yaml as yaml
import skimage as ski
import pathlib as pathlib
# ==============================================================================
DEFEAULT_NOISE_SD = 0.2
# ==============================================================================
def calculate_auto_roi(	image_,	arg_,	output_filename_ ):

  log = lib.logger.LoggerFactory.get_logger()

  # - Assert Image_ type and bit size

  if not np.issubdtype( image_.dtype, np.integer ):
    raise AssertionError(
      "This method only accept graylevel images."
    )

  assert image_.dtype == np.uint8, "Image must be an 8-bit image."

  # - Assert Create results folder
  output_folder_ = os.path.dirname( output_filename_ )
  filename = os.path.basename( output_filename_ ).split( "." )[0]
  
  final_output_filename_ = os.path.join( output_folder_, filename )
  
  csv_directory = os.path.join(output_folder_, 'csv')
  csv_output_filename_ = os.path.join(csv_directory, filename).split(".")[0]

  rois_directory = os.path.join(output_folder_, 'rois')
  roi_output_filename_ = os.path.join(rois_directory, filename).split(".")[0]
  
  pathlib.Path( output_folder_ ).mkdir( parents=True, exist_ok=True )
  pathlib.Path( rois_directory ).mkdir( parents=True, exist_ok=True )
  pathlib.Path( csv_directory ).mkdir( parents=True, exist_ok=True )
  
  assert os.path.isdir( output_folder_ ), "Results folder could not be created."

  # ============================================================================
  # == Parse arg_ to get each parameter

  criteria_metric = str( arg_.get( "criteria", "classic-contrast" ) )
  window_scale = float( arg_.get( "window_scale", 0.3 ) )
  jump_step = float( arg_.get( "jump_step", 1.0 ) )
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

  criteria_function = hashmap_arg_to_function.get( criteria_metric, lib.auto_roi.calculate_contrast_classic )
  # ============================================================================
  # == Invert the image in case for brightfield
  if imaging_mode == 'brightfield':
    image = 255 - image_
  else:
    image = image_


  # ============================================================================
  # == Calculate optimal Window Size
  # ! In case we find out a way to calculate the best optimal window size.
  window_size, jump_step = lib.auto_roi.calculate_window_shape( image_, window_scale, jump_step )

  window_size_x, window_size_y = window_size[ 0 ], window_size[ 1 ]
  jump_step_x, jump_step_y = jump_step[ 0 ], jump_step[ 1 ]

  # ============================================================================
  # == Compute the optimal windows
  windows = ski.util.view_as_windows( image_, ( window_size_x, window_size_y ) )
  auto_rois = { }
  rows = np.arange(0, windows.shape[0], jump_step_x)
  cols = np.arange(0, windows.shape[1], jump_step_y)

  for row in rows:

    for col in cols:

      window_roi = windows[ row, col ]

      if ( np.std( window_roi, ddof=0, dtype=np.float32 ) < DEFEAULT_NOISE_SD ): continue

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

  lib.image_process.save_segmented_masks( auto_rois, roi_output_filename_ )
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
          'width': f"{image_.shape[0]:d} px",
          'height': f"{image_.shape[1]:d} px"
        }
      }
    }

  # with open( f"{output_filename_}.yaml", "w") as file:
  #   yaml.dump(metadata, file, indent=2 )

  with open( f"{final_output_filename_}.json", "w") as file:
    json.dump( metadata, file, indent=2 )

  lib.misc.generate_pdf( metadata, f"{final_output_filename_}.pdf" )
  
  return auto_rois

# ==============================================================================
