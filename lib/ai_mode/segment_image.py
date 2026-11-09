
from lib.log import Logger
from os.path import basename
from micro_sam.automatic_segmentation import automatic_instance_segmentation

# ==============================================================================
def segment_image( image_, predictor_, segmenter_, tile_shape_=None, halo_=None ):
  '''
  Runs micro-sam automatic instance segmentation on one 8-bit grayscale
  image. Returns an int-labeled mask array (0 = background, 1..N = instance
  id), same (height, width) shape as image_. tile_shape_/halo_ enable
  micro-sam's tiled variants for images too large to segment in one pass.
  '''
  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")

  instance_labels = automatic_instance_segmentation(
    predictor = predictor_,
    segmenter = segmenter_,
    input_path = image_,
    tile_shape = tile_shape_,
    halo = halo_,
    verbose = False,
  )

  log.debug(f"Segmented {int(instance_labels.max())} instances")

  return instance_labels
# ==============================================================================
