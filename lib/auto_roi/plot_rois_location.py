
import numpy as np
import skimage as ski
import matplotlib
import gc
import matplotlib.pyplot as plt
plt.switch_backend('agg')
# ==============================================================================
OUTPUT_FORMAT = 'svg'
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
  
  gc.collect()
  
  font = {
    'family': 'serif',
    'color': 'white',
    'weight': 'normal',
    'size': 8,
  }

  idx = 0
  pad = 0.00
  line_thickness = 5
  plt.close('all')
  fig = plt.figure(num=1, figsize=(15, 15), clear=True)

  if len(image_.shape) == 2:
    image_with_square = np.stack([image_] * 3, axis=-1)

  else:
    image_with_square = np.copy(image_)

  for key, value in optimal_windows_.items():

    row = key[0]
    col = key[1]
    criteria = value[0]
    roi = value[1]

    top_left = ( row, col )

    bottom_right = (
      row + window_size_x_ ,
      col + window_size_x_ 
    )

    for offset in np.arange( line_thickness ):

      rr, cc = ski.draw.rectangle_perimeter(
        start = (top_left[0] - offset, top_left[1] - offset),
        end = (bottom_right[0] + offset, bottom_right[1] + offset),
        shape = image_with_square.shape[:2],
        clip = True,
      )

      image_with_square[rr, cc, 0] = 255 # - Red channel
      image_with_square[rr, cc, 1] = 0   # - Green channel
      image_with_square[rr, cc, 2] = 0   # - Blue channel

    fig.text(
      bottom_right[1], bottom_right[0],
      f'{criteria:.4f}',
      fontdict=font,
      ha='right',
      va='bottom'
    )

    plt.imshow( image_with_square )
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

  fig.savefig(
    f"{results_folder_}/{clean_file_name_}_{criteria_metric_}_{window_scale_}.{OUTPUT_FORMAT}",
    dpi = 300,
    bbox_inches = 'tight',
    pad_inches = pad,
    transparent = True
  )

  plt.close( 'all' )
  gc.collect()