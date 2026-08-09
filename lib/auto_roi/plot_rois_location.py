from lib.log import Logger
from gc import collect
import numpy as np
from os.path import basename
from skimage.draw import rectangle_perimeter
import matplotlib 
import matplotlib.pyplot as plt
matplotlib.use('Agg')
# ==============================================================================
OUTPUT_FORMAT = 'png'
# ==============================================================================
def plot_rois_location(
    image_,
    optimal_windows_,
    window_size_x_,
    criteria_metric_,
    output_filename_,
    window_scale_,
  ):
  """
  Plot the optimal windows with ROI and their criteria values.
  """
  
  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")
  log.debug(f"Image Shape: {image_.shape}")
  log.debug(f"Criteria Metric: {criteria_metric_}")
  log.debug(f"Output Filename: {output_filename_}")
  log.debug(f"Window Scale: {window_scale_}")
  
  collect()
  # ! Bug overwriting ROIS in batch mode, make it unique 
  
  font = {
    'family': 'serif',
    # 'color': 'red',
    'color': 'yellow',
    'color': 'yellow',
    'weight': 'normal',
    'size': 16,
  }
  
  pad = 0.00
  line_thickness = 5
  
  plt.close('all')
  fig, ax = plt.subplots(num=1, figsize=(15, 15), dpi=300)

  if len( image_.shape ) == 2:
    image_with_square = np.stack([image_] * 3, axis=-1)

  else:
    image_with_square = np.copy(image_)

  for index, (key, value) in enumerate( optimal_windows_.items() ):

    row = key[0]
    col = key[1]
    criteria = value[0]

    top_left = ( row, col )

    bottom_right = (
      row + window_size_x_ ,
      col + window_size_x_ 
    )

    for offset in np.arange( line_thickness ):

      rr, cc = rectangle_perimeter(
        start = (top_left[0] - offset, top_left[1] - offset),
        end = (bottom_right[0] + offset, bottom_right[1] + offset),
        shape = image_with_square.shape[:2],
        clip = True,
      )

      image_with_square[rr, cc, 0] = 255 # - Red channel
      # image_with_square[rr, cc, 1] = 0 # - Green channel
      image_with_square[rr, cc, 1] = 215 # - Green channel
      image_with_square[rr, cc, 2] = 0   # - Blue channel

    ax.text(
      bottom_right[1], bottom_right[0],
      f'{index+1}',
      fontdict=font,
      ha='right',
      va='bottom',
      # color='red'
      color='yellow'
    )

  plt.axis('off')
  plt.imshow( image_with_square )

  plt.tight_layout(
    pad = pad,
    w_pad = pad,
    h_pad = pad,
  )

  plt.subplots_adjust(
    wspace = pad,
    hspace = pad,
  )
  format_window_scale_ = str(window_scale_).replace('.', '-')
  fig.savefig(
    f"{output_filename_}_criteria-{criteria_metric_}_window-scale-{format_window_scale_}.{OUTPUT_FORMAT}",
    format=OUTPUT_FORMAT,
    bbox_inches = 'tight',
    pad_inches = pad,
    transparent = False
  )

  plt.close( 'all' )
  collect()