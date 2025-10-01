
import os as os
import lib as lib
import numpy as np
import scipy as sp
import copy as copy
import pandas as pd
import skimage as ski
import icecream as ic
import pathlib as pathlib
import matplotlib.pyplot as plt
from .save_segmented_masks import save_segmented_masks
# ==============================================================================
# >> CONSTANTS
OUTPUT_FORMAT = 'png'
DEFEAULT_NOISE_SD = 0.3
DEFEAULT_NOISE_SNR = 5.0
COR_THRESHOLD = 0.3
# ==============================================================================
lib.logger.LoggerFactory.configure()
log = lib.logger.LoggerFactory.get_logger()
# ==============================================================================
# >> Optimal Window Size
def calculate_window_shape( image_ , scale_=0.4, jump_=0.1 ):
  '''
    Returns the optimal window size and jump step
  '''

  scale_x = scale_
  scale_y = scale_

  window_size = ( scale_x * image_.shape[0] , scale_y * image_.shape[1] )
  # jump_step = tuple( max(2, int(x/2)) for x in window_size )

  std_signal = np.std(image_)
  jump_step = ( int(window_size[0]*jump_), int(window_size[1]*jump_) )

  return window_size, jump_step

# ==============================================================================
# >> Criterias
def calculate_contrast_classic( window_ ):

  contrast_classic = np.std( window_ )

  return contrast_classic

# - ----------------------------------------------------------------------------
def calculate_image_snr( window_ ):

  avg_int = np.mean( window_ )
  std_int = np.std( window_ )

  image_snr = float( avg_int**2 /std_int**2 ) if std_int != 0.0 else 0.0

  return image_snr

# - ----------------------------------------------------------------------------
def calculate_image_energy( window_ ):

  edges_x = ski.filters.sobel_h( window_ )
  edges_y = ski.filters.sobel_v( window_ )

  image_energy = np.sum( np.sqrt(edges_x**2 + edges_y**2) )

  return image_energy

# - ----------------------------------------------------------------------------
def calculate_image_entropy( window_ ):

  bins = 256
  histogram, _ = np.histogram(
    window_.ravel(),
    bins=bins,
    range=(0, bins)
  )
  prob_dist = histogram / histogram.sum()
  image_entropy = sp.stats.entropy( prob_dist, base=2)

  return image_entropy

# - ----------------------------------------------------------------------------
def calculate_glcm_homogenity( window_ ):
  # ! Substitute with our homemade method

  glcm = ski.feature.graycomatrix(
    window_,
    [1],
    [0, np.pi/4, np.pi/2, 3*np.pi/4],
    levels=256,
    symmetric=True
  )
  glcm_homogenity = np.mean( ski.feature.graycoprops( glcm, 'homogeneity' ) )

  return glcm_homogenity

# - ----------------------------------------------------------------------------
def calculate_glcm_energy( window_ ):
  # ! Substitute with our homemade method

  glcm = ski.feature.graycomatrix(
    window_,
    [1],
    [0, np.pi/4, np.pi/2, 3*np.pi/4],
    levels=256,
    symmetric=True
  )
  glcm_energy = np.mean( ski.feature.graycoprops( glcm, 'energy' ) )

  return glcm_energy

# - ----------------------------------------------------------------------------
def calculate_glcm_contrast( window_ ):
  # ! Substitute with our homemade method

  glcm = ski.feature.graycomatrix(
    window_,
    [1],
    [0, np.pi/4, np.pi/2, 3*np.pi/4],
    levels=256,
    symmetric=True
  )
  glcm_contrast = np.mean( ski.feature.graycoprops( glcm, 'contrast' ) )

  return glcm_contrast

# - ----------------------------------------------------------------------------
def calculate_glcm_entropy( window_ ):
  # ! Substitute with our homemade method

  glcm = ski.feature.graycomatrix(
    window_,
    [1],
    [0, np.pi/4, np.pi/2, 3*np.pi/4],
    levels=256,
    symmetric=True
  )
  glcm_entropy = np.mean( ski.feature.graycoprops( glcm, 'entropy' ) )

  return glcm_entropy

# ==============================================================================
def plot_rois_location(
    image_,
    optimal_windows_,
    window_size_x_,
    criteria_metric_,
    results_folder_,
    clean_file_name_,
    window_scale_,
  ):

  """
  Plot the optimal windows with ROI and their criteria values.
  """

  font = {
    'family': 'serif',
    'color': 'white',
    'weight': 'normal',
    'size': 8,
  }

  pad = 0.00

  idx = 0
  fig, ax = plt.subplots( 1,1, figsize=(15, 15))
  image_with_square = np.copy( image_ )

  for key, value in optimal_windows_.items():

    row = key[0]
    col = key[1]
    criteria = value[0]
    roi = value[1]

    top_left = ( row, col )

    bottom_right = (
      row + window_size_x_,
      col + window_size_x_
    )

    rr, cc = ski.draw.rectangle_perimeter(
      start=top_left,
      end=bottom_right,
      shape=image_with_square.shape,
      clip=True,
    )

    image_with_square[rr, cc] = 255

    ax.text(
      bottom_right[1], bottom_right[0],
      f'{criteria:.4f}',
      fontdict=font,
      # bbox = dict( facecolor='black', alpha=1.0, edgecolor='none' ),
      ha='right',
      va='bottom'
    )

    ax.imshow( image_with_square, cmap='gray' )
    ax.axis('off')

    plt.tight_layout(
      pad = pad,
      w_pad = pad,
      h_pad = pad,
    )

    plt.subplots_adjust(
      wspace = pad,
      hspace = pad,
    )

  # plt.show()
  fig.savefig(
    f"{results_folder_}/{clean_file_name_}_{criteria_metric_}_{window_scale_}.{OUTPUT_FORMAT}",
    dpi = 600,
    bbox_inches = 'tight',
    pad_inches = pad,
    transparent = True
  )

  plt.close( fig )

# ==============================================================================
def analyze_auto_roi(
  optimal_windows_,
  criteria_metric_,
  window_scale_,
  results_folder_,
  clean_file_name_
 ):

  criteria_list = []

  for position, criteria_value in optimal_windows_.items():
    criteria_list.append( criteria_value[ 0 ] )

  criteria_mean = np.mean( criteria_list )
  criteria_median = np.median( criteria_list )
  criteria_std = np.std( criteria_list )

  results = {
    'Criteria': [ criteria_metric_ ],
    'Mean': [ criteria_mean ],
    'Median': [ criteria_median ],
    'SD': [ criteria_std ],
    'Window Scale': [ window_scale_ ]
  }

  results_df = pd.DataFrame( results )

  results_df.to_csv(
    f"{results_folder_}/{clean_file_name_}_{criteria_metric_}_{window_scale_:.2f}.csv",
    index=False
  )

# ==============================================================================
def are_correlated_pearson( old_roi_, new_roi_ ):
  pcc, p_value =  ski.measure.pearson_corr_coeff( old_roi_, new_roi_ )
  return False if np.abs( pcc ) < COR_THRESHOLD else True

# ==============================================================================
def are_correlated_fft( old_roi_, new_roi_ ):

  old_roi_norm = (old_roi_ - np.mean(old_roi_)) / np.std(old_roi_)
  new_roi_norm = (new_roi_ - np.mean(new_roi_)) / np.std(new_roi_)

  correlation = np.fft.ifft2(
      np.fft.fft2( old_roi_norm ) * np.conj(np.fft.fft2( new_roi_norm ))
  ).real

  correlation = correlation / (old_roi_.shape[0] * old_roi_.shape[1])
  return correlation

# ==============================================================================
def are_manders_overlap_coefficient( old_roi_, new_roi_ ):
  moc = ski.measure.manders_coloc_coeff( old_roi_, new_roi_ )
  return False if np.abs( moc ) < COR_THRESHOLD else True

# ==============================================================================
def intercept( old_roi_, new_roi_, roi_size_ ):

  old_roi = np.array( [old_roi_[0], old_roi_[1]] )
  new_roi = np.array( [new_roi_[0], new_roi_[1]] )

  distance = np.sqrt( (old_roi[0] - new_roi[0])**2 + (old_roi[1] - new_roi[1])**2 )

  return True if distance < roi_size_ else False

# ==============================================================================
def remove_correlated_roi( roi_dict_, best_worst_, num_samples_ ):

  # ! ROI with best and worst criterias

  sorted_window = dict(
    {
      key: value for key, value in sorted(
        roi_dict_.items(),
        key = lambda criteria: criteria[1][0],
        reverse=best_worst_
      )
    }
  )

  current_key = next( iter( sorted_window ) )
  current_value = sorted_window[ current_key ]

  final_result_window = {}
  final_result_window[ current_key ] = current_value
  
  current_window = current_value[1]
  roi_window_size = current_window.shape[0]
  
  copy_sorted_window = copy.deepcopy( sorted_window )

  while len( sorted_window ) > 0 :

    for next_key, next_value in sorted_window.items():
      
      copy_sorted_window.pop( next_key )
      
      if not intercept( current_key, next_key, roi_window_size ):
        
        copy_sorted_window[ next_key ] = next_value

    # If i didn't pop any next_key from the current copy_sorted_window, it means
    # that there no more non-intercepted roi.
    if sorted_window == copy_sorted_window:
      break
    
    sorted_window = copy.deepcopy( copy_sorted_window )

    # If I have don't enough samples and I still have ROI to evaluate wihtin 
    # sorted_window I move the current to the next and repeat the process.
    if len( final_result_window ) < num_samples_ and len( sorted_window ) > 0:
      final_result_window[ current_key ] = current_value
      current_key = next( iter( sorted_window ) )
      current_value = sorted_window[ current_key ]

  assert len( final_result_window ) > 0, "No uncorrelated ROI found!"
  return final_result_window

# ==============================================================================
def remove_zero_sd_roi( roi_list_ ):
  '''
  Empty ROI cannot be have their correlation evaluated. They can neither be
  labeled as correlated or not correlated, rather undefined. Thus removing ROi
  with low SD ensure that only image with valid signal can be evaluated.
  '''

  valid_rois = {}

  for key, value in roi_list_.items():

    roi = value[1]

    if ( np.std( roi ) >= DEFEAULT_NOISE_SD ):

      valid_rois[ key ] = value

  assert len( valid_rois ) > 0, "No valid ROI found!"

  return valid_rois

# ==============================================================================
# def is_similar(  old_roi_, new_roi_ ):
#   # REF: https://scikit-image.org/docs/0.25.x/auto_examples/transform/plot_ssim.html
#   similarity_index = ski.metrics.structural_similarity(old_roi_, new_roi_)

#   return similarity_index
# ==============================================================================
# == Main Function
def calculate_auto_roi(	image_,	arg_,	file_name_):

  # - Assert Image_ type and bit  size

  if not np.issubdtype( image_.dtype, np.integer ):
    raise AssertionError(
      "This method only accept graylevel images."
    )

  assert image_.dtype == np.uint8, "Image must be an 8-bit image."

  # - Assert Create results folder
  current_dir = pathlib.Path(__file__).parent.resolve()
  parent_dir = current_dir.parent
  results_folder =  os.path.join( parent_dir, "results" )
  clean_file_name_ = file_name_.split( "." )[0]
  os.makedirs( results_folder, exist_ok=True)

  assert os.path.isdir( results_folder ), "Results folder could not be created."

  # ============================================================================
  # == Criteria of optimal ROI

  criteria_metric = str( arg_.get( "Criteria", "classic-contrast" ) )
  window_scale = float( arg_.get( "Window Scale", 0.3 ) )
  jump_step = float( arg_.get( "Jump Step", 1.0 ) )
  num_samples = int( arg_.get( "Number Samples", 5 ) )
  rank = best_worst = str( arg_.get("Rank", "lowest" ) )
  plot_rois = bool( arg_.get( "Plot", True ) )
  best_worst = False if rank.lower() == 'lowest' else True

  hashmap_arg_to_function = {
    "glcm-homogenity" : calculate_glcm_homogenity,
    "glcm-energy" : calculate_glcm_energy,
    "glcm-entropy" : calculate_glcm_entropy,
    "glcm-contrast" :  calculate_glcm_contrast,
    "signal-energy" : calculate_image_energy,
    "signal-entropy" : calculate_image_entropy,
    "signal-snr" : calculate_image_snr,
    "classic-contrast" : calculate_contrast_classic,
    # ** In case you forget again the classical constrast is the variance.
    # ** You keep forgeting that the variance is not being represented here,
    # ** but it is in the contrast.
  }

  # ! To implement UX: Raised AssertionError must trigger GUI pop-ups.
  criteria_function = hashmap_arg_to_function.get( criteria_metric, calculate_contrast_classic )

  # ============================================================================
  # == Calculate optimal Window Size

  # ! Pre calculate the optimal window size and optimal jump step
  window_size, jump_step = calculate_window_shape( image_, window_scale, jump_step )
  window_size_x, window_size_y = window_size[0], window_size[1]
  jump_step_x, jump_step_y = jump_step[0], jump_step[1]

  # ============================================================================
  # == Compute the optimal windows

  windows = ski.util.view_as_windows( image_, (window_size_x, window_size_y) )
  auto_rois = {}

  for row in np.arange( 0, windows.shape[ 0 ], jump_step_x ):

    for col in np.arange( 0, windows.shape[ 1 ], jump_step_y ):

      window_roi = windows[ row, col ]
      if np.std( window_roi ) < DEFEAULT_NOISE_SD:
        continue
      criteria = criteria_function( window_roi )
      auto_rois[(row, col)] = [criteria, window_roi]

  # ! ROI with mean and median criterias
  # Select the rois which criteria is the average and median of the group
  # auto_rois

  # ! remove nearby correlated ROIs
  # auto_rois = remove_zero_sd_roi( auto_rois )
  auto_rois = remove_correlated_roi( auto_rois, best_worst, num_samples )
  # ic.ic( auto_rois )
  # optimal_windows = [
  #   (int(key[0]), int(key[1])), values) for key, values in auto_rois
  # ]

  analyze_auto_roi(
    auto_rois,
    criteria_metric,
    window_scale,
    results_folder,
    clean_file_name_
  )

  # ============================================================================
  # == Plot the ROI windows

  if plot_rois:
    plot_rois_location(
      image_ = image_ ,
      optimal_windows_ = auto_rois ,
      window_size_x_ = window_size_x ,
      criteria_metric_ = criteria_metric ,
      results_folder_ = results_folder ,
      clean_file_name_ = clean_file_name_ ,
      window_scale_ = window_scale
    )

  # ============================================================================
  # == Save the ROI masks
  # roi_masks = [ values_list[1] for keys, values_list in auto_rois. items() ]


  # mask_names = [
  #   f"{clean_file_name_}_auto-roi_{criteria_metric}_{values_list[0]}"
  #   for row, col, values_list in auto_rois
  # ]

  # zipped_masks = list( zip( roi_masks, mask_names ) )

  # [
  #   save_segmented_masks( roi_mask, roi_name, f"{results_folder}" )
  #   for roi_mask, roi_name in zipped_masks
  # ]

  return auto_rois

# ==============================================================================

def auto_roi( image_list_, arg_, file_name_ ):

  assert len( image_list_) >= 1, f"""
  Logic error while calculating auto-roi! Only one image should be passed at the
  time. This error most likely occured because the user call auto-roi multiple
  times!
  """

  image = image_list_[0]
  results_list = calculate_auto_roi(image, arg_, file_name_ )

  return results_list

# ==============================================================================
# == Unit test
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

  auto_roi(
    image_list_ = test_image,
    arg_ = arg,
    file_name_ = "test_image.png"
  )

# ==============================================================================