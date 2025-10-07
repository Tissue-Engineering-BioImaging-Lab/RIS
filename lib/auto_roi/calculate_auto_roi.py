
import os as os 
import lib as lib
import numpy as np
import pathlib as pathlib
import skimage as ski
import lib.auto_roi
from lib.stats.plot_dataset import RESULTS_FOLDER
# ==============================================================================
DEFEAULT_NOISE_SD = 0.2
RESULTS_FOLDER = "../results/simulation/"
# ==============================================================================
def calculate_auto_roi(	image_,	arg_,	file_name_):
  
  log = lib.logger.LoggerFactory.get_logger()

  # - Assert Image_ type and bit size

  if not np.issubdtype( image_.dtype, np.integer ):
    raise AssertionError(
      "This method only accept graylevel images."
    )

  assert image_.dtype == np.uint8, "Image must be an 8-bit image."

  # - Assert Create results folder
  current_dir = pathlib.Path(__file__).parent.resolve()
  parent_dir = current_dir.parent
  results_folder =  os.path.join( parent_dir, f"{RESULTS_FOLDER}" )
  clean_file_name_ = file_name_.split( "." )[0]
  os.makedirs( results_folder, exist_ok=True)

  assert os.path.isdir( results_folder ), "Results folder could not be created."

  # ============================================================================
  # == Criteria of optimal ROI

  criteria_metric = str( arg_.get( "Criteria", "classic-contrast" ) )
  window_scale = float( arg_.get( "Window Scale", 0.3 ) )
  jump_step = float( arg_.get( "Jump Step", 1.0 ) )
  num_samples = int( arg_.get( "Number Samples", 5 ) )
  rank = str( arg_.get("Rank", "lowest" ) ).lower()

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
  }

  # ! To implement UX: Raised AssertionError must trigger GUI pop-ups.
  criteria_function = hashmap_arg_to_function.get( criteria_metric, lib.auto_roi.calculate_contrast_classic )

  # ============================================================================
  # == Calculate optimal Window Size

  # ! Pre calculate the optimal window size and optimal jump step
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

  # ! ROI with mean and median criterias
  # Select the rois which criteria is the average and median of the group
  # auto_rois

  # ! remove nearby correlated ROIs
  auto_rois = lib.auto_roi.remove_correlated_roi( auto_rois, rank, num_samples )

  # ============================================================================
  # == Analyze the results
  lib.auto_roi.analyze_auto_roi(
    auto_rois,
    criteria_metric,
    window_scale,
    results_folder,
    clean_file_name_
  )
  # ============================================================================
  # == Plot and Save the ROIs
  lib.auto_roi.plot_rois_location(
    image_ = image_ ,
    optimal_windows_ = auto_rois ,
    window_size_x_ = window_size_x ,
    criteria_metric_ = criteria_metric ,
    results_folder_ = results_folder ,
    clean_file_name_ = clean_file_name_ ,
    window_scale_ = window_scale
  )

  # rois_names = [
  #   f"{clean_file_name_}_auto-roi_{criteria_metric}_{values_list[0]}"
  #   for row, col, values_list in auto_rois
  # ]

  # zipped_rois = list( zip( auto_rois, rois_names ) )

  # [
  #   lib.image_process.save_segmented_masks( rois, roi_name, f"{results_folder}" )
  #   for rois, roi_name in zipped_rois
  # ]

  return auto_rois

# ==============================================================================

if __name__ == "__main__":
  
  image = np.zeros((100, 100), dtype=int)
  image[30:50, 30:50] = 255
  image[50:70, 50:70] = 255
  image[50:70, 30:50] = 255//2
  image[30:50, 50:70] = 255//2

  test_image = []
  test_image.append( image )

  arg = {
    'Criteria': "classic-contrast",
    'Window Scale': 0.3,
    'Jump Step': 1.0,
    'Number Samples': 5,
    "rank": "lowest"
  }

  lib.auto_roi.auto_roi(
    image_list_ = test_image,
    arg_ = arg,
    file_name_ = "test_image.png"
  )