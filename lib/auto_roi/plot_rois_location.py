from lib.log import Logger
from gc import collect
import numpy as np
from os.path import basename
from PIL import Image, ImageDraw, ImageFont
# ==============================================================================
OUTPUT_FORMAT = 'PNG'
LINE_THICKNESS = 5
ROI_BOX_COLOR = ( 255, 215, 0 )   # gold, matches the original (R=255,G=215,B=0)
ROI_LABEL_COLOR = ( 255, 255, 0 ) # yellow, matches the original mpl 'yellow'
ROI_LABEL_FONT_SIZE = 40
ROI_LABEL_PADDING = 8 # keeps the rank label clear of the box's own border line
# ==============================================================================
def plot_rois_location(
    image_,
    optimal_windows_,
    window_size_x_,
    criteria_metric_,
    output_filename_,
    window_scale_,
    file_tag_ = "",
  ):
  """
  Draw the optimal windows as ROI boxes with their rank label and save a
  PNG next to output_filename_.

  Renders directly with Pillow instead of a matplotlib Figure/Axes/imshow
  pipeline: a matplotlib Agg canvas rasterizes the whole image through a
  DPI-scaled render pass (here 15x15in @ 300dpi = a fixed 4500x4500px
  canvas regardless of the input image's actual resolution) even though
  all that's needed is "draw a few rectangles and numbers on top of an
  existing raster". PIL's ImageDraw operates on the image's native
  resolution directly and skips that rasterization pass entirely, which
  is both faster and avoids silently up/down-scaling the saved image
  relative to its source.
  """

  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")
  log.debug(f"Image Shape: {image_.shape}")
  log.debug(f"Criteria Metric: {criteria_metric_}")
  log.debug(f"Output Filename: {output_filename_}")
  log.debug(f"Window Scale: {window_scale_}")

  if image_.ndim == 2:
    image_with_square = np.stack( ( image_, image_, image_ ), axis=-1 )
  else:
    image_with_square = np.array( image_, copy=True )

  canvas = Image.fromarray( image_with_square )
  draw = ImageDraw.Draw( canvas )
  font = ImageFont.load_default( size=ROI_LABEL_FONT_SIZE )

  for index, (key, _value) in enumerate( optimal_windows_.items() ):

    row, col = key[0], key[1]

    top_left = ( col, row )
    bottom_right = ( col + window_size_x_, row + window_size_x_ )

    draw.rectangle(
      ( top_left, bottom_right ),
      outline = ROI_BOX_COLOR,
      width = LINE_THICKNESS,
    )

    label = f"{index+1}"
    label_bbox = draw.textbbox( ( 0, 0 ), label, font=font )
    label_width = label_bbox[2] - label_bbox[0]
    label_height = label_bbox[3] - label_bbox[1]
    label_inset = LINE_THICKNESS + ROI_LABEL_PADDING
    label_x = bottom_right[0] - label_width - label_inset
    label_y = bottom_right[1] - label_height - label_inset

    draw.text(
      ( label_x, label_y ),
      label,
      fill = ROI_LABEL_COLOR,
      font = font,
    )

  format_window_scale_ = str(window_scale_).replace('.', '-')
  file_suffix = f"_{file_tag_}" if file_tag_ else ""
  output_path = (
    f"{output_filename_}_criteria-{criteria_metric_}"
    f"_window-scale-{format_window_scale_}{file_suffix}.{OUTPUT_FORMAT.lower()}"
  )
  canvas.save( output_path, format=OUTPUT_FORMAT )

  collect()
