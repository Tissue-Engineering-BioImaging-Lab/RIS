
import torch
import warnings
from lib.log import Logger
from os.path import basename
from micro_sam.automatic_segmentation import get_predictor_and_segmenter

DEFAULT_MODEL_TYPE = "vit_b_lm"
DEFAULT_SEGMENTATION_MODE = "ais"

_model_cache = { }
_cuda_usable_cache = None

# ==============================================================================
def _cuda_is_actually_usable( ):
  '''
  torch.cuda.is_available() only confirms a CUDA driver/device is present,
  not that this specific torch build ships kernels for that device's
  compute capability - on older GPUs (e.g. a Quadro M1000M, CC 5.0) with a
  torch wheel built for newer CCs only, is_available() returns True but
  the first real kernel launch raises `CUDA error: no kernel image is
  available for execution on the device`. A tiny real matmul is the only
  reliable way to tell the two apart ahead of a multi-second model load.
  Result is cached: the answer cannot change within one process.
  '''
  global _cuda_usable_cache
  if _cuda_usable_cache is not None:
    return _cuda_usable_cache

  if not torch.cuda.is_available( ):
    _cuda_usable_cache = False
    return False

  # torch warns (UserWarning, "Found GPUn ... compute capability ...") on
  # its own the moment anything touches an unsupported-CC device - exactly
  # the case this probe exists to detect. The fallback below already
  # handles it correctly; only the console noise needs suppressing.
  with warnings.catch_warnings( ):
    warnings.filterwarnings( "ignore", category = UserWarning, module = r"torch\.cuda.*" )
    try:
      ( torch.zeros( ( 1, 1 ), device = "cuda" ) @ torch.zeros( ( 1, 1 ), device = "cuda" ) ).cpu( )
      _cuda_usable_cache = True
    except Exception:
      _cuda_usable_cache = False

  return _cuda_usable_cache
# ==============================================================================
def load_segmentation_model( model_type_=DEFAULT_MODEL_TYPE, segmentation_mode_=DEFAULT_SEGMENTATION_MODE, device_=None, is_tiled_=False ):
  '''
  Loads (and caches) a micro-sam predictor + segmenter pair. Checkpoints
  auto-download from the open bioimage.io bucket on first use. Repeat calls
  with the same arguments return the cached pair instead of reloading the
  model.
  '''
  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")

  if device_ is None:
    device_ = "cuda" if _cuda_is_actually_usable( ) else "cpu"
    log.debug(f"Auto-detected device: {device_}")
  cache_key = ( model_type_, segmentation_mode_, device_, bool( is_tiled_ ) )

  if cache_key in _model_cache:
    log.debug(f"Reusing cached segmentation model: {cache_key}")
    return _model_cache[ cache_key ]

  log.debug(f"Loading segmentation model: {cache_key}")
  Logger.flush_all()

  with warnings.catch_warnings( ):
    # Same unsupported-CC console noise as _cuda_is_actually_usable(), in
    # case device_ was passed explicitly (bypassing that probe) or
    # micro-sam/torch re-touch CUDA device properties while loading.
    warnings.filterwarnings( "ignore", category = UserWarning, module = r"torch\.cuda.*" )
    predictor, segmenter = get_predictor_and_segmenter(
      model_type = model_type_,
      device = device_,
      segmentation_mode = segmentation_mode_,
      is_tiled = bool( is_tiled_ ),
    )

  _model_cache[ cache_key ] = ( predictor, segmenter )

  return predictor, segmenter
# ==============================================================================
