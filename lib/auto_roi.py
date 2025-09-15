
import os as os
import numpy as np
import scipy as sp
import skimage as ski
import icecream as ic
import pathlib as pathlib
import matplotlib.pyplot as plt
from .save_segmented_masks import save_segmented_masks

# ==============================================================================
# == Optimal Window Size
def calculate_optimal_window( image_ , scale_=0.4, jump_=0.1 ):
  '''
    Returns the optimal window size and jump step
  '''
  scale_x = scale_
  scale_y = scale_

  # ! What is the best window size for microscopy images. 
  # ! At the moment we only have guidelines for medical modalities 
  # ! We need to research this topic for our modalities

  window_size = ( scale_x * image_.shape[0] , scale_y * image_.shape[1] )
  # jump_step = tuple( max(2, int(x/2)) for x in window_size )

  # ! I have no idea on how to calculate the best value for jump step.
  # ! If there is a lot of noise we should increase the jump step

  std_signal = np.std(image_)
  jump_step = ( int(window_size[0]*jump_), int(window_size[1]*jump_) )

  return window_size, jump_step

# ==============================================================================
# == Criterias
def calculate_contrast_classic( window_ ):
  
  if ski.exposure.is_low_contrast( window_ ):
    contrast_classic = 0
  
  else:
    contrast_classic = np.std( window_ )

  return contrast_classic

# - ----------------------------------------------------------------------------
def calculate_image_snr( window_ ):
  
  if ski.exposure.is_low_contrast( window_ ):
    image_snr = 0
  
  else:
    avg_int = np.mean( window_ )
    std_int = np.std( window_ )
    
    image_snr = float( avg_int**2/std_int**2 ) if std_int != 0.0 else 0.0
  
  return image_snr

# - ----------------------------------------------------------------------------
def calculate_image_energy( window_ ):
  if ski.exposure.is_low_contrast( window_ ):
    image_energy = 0

  else:
    edges_x = ski.filters.sobel_h( window_ )
    edges_y = ski.filters.sobel_v( window_ )

    image_energy = np.sum( np.sqrt(edges_x**2 + edges_y**2) )

  return image_energy

# - ----------------------------------------------------------------------------
def calculate_image_entropy( window_ ):
  
  if ski.exposure.is_low_contrast( window_ ):
    image_entropy = 0
  
  else:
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
  if ski.exposure.is_low_contrast( window_ ):
    glcm_homogenity = 0

  else:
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
  if ski.exposure.is_low_contrast( window_ ):
    glcm_energy = 0

  else:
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
  
  if ski.exposure.is_low_contrast( window_ ):
    glcm_contrast = 0

  else:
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
  
  if  ski.exposure.is_low_contrast( window_ ):
    glcm_entropy = 0

  else:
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
# == Main Function
def calculate_auto_roi(	image_,	arg_,	file_name_):
  # ============================================================================
  # == Assertion Test
  # - Image_ type

  if not np.issubdtype( image_.dtype, np.integer ):
    raise AssertionError(
      "This method only accept graylevel images."
    )

  assert image_.dtype == np.uint8, "Image must be an 8-bit image."

  # - Create results folder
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
  window_size, jump_step = calculate_optimal_window( image_, window_scale, jump_step )
  window_size_x, window_size_y = window_size[0], window_size[1]
  jump_step_x, jump_step_y = jump_step[0], jump_step[1]

  # ============================================================================
  # == Compute the optimal windows

  windows = ski.util.view_as_windows( image_, (window_size_x, window_size_y) )
  auto_rois = {}

  for i in np.arange( 0, windows.shape[0], jump_step_x ):
    
    for j in np.arange( 0, windows.shape[1], jump_step_y ):
      
      window = windows[i, j]
      criteria = criteria_function( window )
      auto_rois[(i, j)] = [criteria, window]

  sorted_optimal_rois = sorted(
    auto_rois.items(), key=lambda item: item[1][0], reverse=best_worst 
  )[:num_samples]

  optimal_windows = [
    (int(key[0]), int(key[1]), values) for key, values in sorted_optimal_rois
  ]

  # ! ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
  # ! Calculate the SD of the criteria considering all the ROI's criteria.
  # ! ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

  # ============================================================================
  # == Plot the ROI windows
  font = {
    'family': 'serif',
    'color': 'white',
    'weight': 'normal',
    'size': 8,
  }
  pad = 0.00
  if plot_rois:

    idx = 0
    fig, ax = plt.subplots( 1,1, figsize=(15, 5))
    image_with_square = np.copy( image_ )

    for row, col, values_list in optimal_windows:

      top_left = ( row, col )

      bottom_right = (
        row + window_size_x,
        col + window_size_x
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
        f'{values_list[0]:.2f}',
        fontdict=font,
        # bbox = dict( facecolor='black', alpha=1.0, edgecolor='none' ),
        ha='right',
        va='bottom'
      )

      ax.imshow( image_with_square, cmap='gray' )
      ax.axis('off')

      # ax[1].imshow( values_list[1] ,cmap = 'gray') 
      # ax[1].axis('off')

      plt.axis('off')

      plt.tight_layout(
        pad = pad,
        w_pad = pad,
        h_pad = pad,
      )

      plt.subplots_adjust(
        wspace = pad,
        hspace = pad,
      )

      idx += 1

    # ! Save as TIF as well
    # ! Save each ROI independently in different files
    ski.io.imsave(
      f"{results_folder}/{clean_file_name_}_{criteria_metric}_{idx}.png",
      image_with_square
    )

    fig.savefig(
      f"{results_folder}/{clean_file_name_}_{criteria_metric}_{idx}.png",
      dpi = 600,
      bbox_inches = 'tight',
      pad_inches = pad,
      transparent = True
    )

    plt.close( fig )
  # ! ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

  roi_masks = [ values_list[1] for row, col, values_list in optimal_windows ]

  mask_names = [
    f"{clean_file_name_}_auto-roi_{criteria_metric}_{values_list[0]}"
    for row, col, values_list in optimal_windows
  ]

  zipped_masks = list( zip( roi_masks, mask_names ) )

  # [
  #   save_segmented_masks( roi_mask, roi_name, f"{results_folder}" )
  #   for roi_mask, roi_name in zipped_masks
  # ]

  return roi_masks

# ==============================================================================
def auto_roi( image_list_, arg_, file_name_ ):

  # ! image_list should be a list of a single element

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

  # ! ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
  # ! Use Nadia's image as a second test example
  # ! ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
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