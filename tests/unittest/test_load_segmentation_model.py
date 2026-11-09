
import torch
import importlib
# lib.ai_mode's __init__.py does `from .load_segmentation_model import
# load_segmentation_model`, which rebinds the `load_segmentation_model`
# attribute on the `lib.ai_mode` package to the *function* - so
# `import lib.ai_mode.load_segmentation_model as X` (resolved via attribute
# lookup on the parent package for the dotted "as" form) would silently
# hand back that function, not the submodule. importlib.import_module
# fetches the actual submodule object directly, sidestepping that.
load_segmentation_model_module = importlib.import_module( "lib.ai_mode.load_segmentation_model" )
# ==============================================================================
def _reset_cuda_usable_cache():
  load_segmentation_model_module._cuda_usable_cache = None
# ==============================================================================
def test_cuda_unavailable_is_not_usable( monkeypatch ):
  _reset_cuda_usable_cache()
  monkeypatch.setattr( torch.cuda, "is_available", lambda: False )

  assert load_segmentation_model_module._cuda_is_actually_usable( ) is False
# ==============================================================================
def test_cuda_available_but_kernel_launch_fails_falls_back_to_unusable( monkeypatch ):
  # Reproduces the real failure measured on this machine: torch.cuda.
  # is_available() reports True (driver/device present), but the
  # installed torch build has no kernels for the device's compute
  # capability, so any real kernel launch raises.
  _reset_cuda_usable_cache()
  monkeypatch.setattr( torch.cuda, "is_available", lambda: True )

  def _raise_no_kernel_image( *args, **kwargs ):
    raise RuntimeError( "CUDA error: no kernel image is available for execution on the device" )

  monkeypatch.setattr( torch, "zeros", _raise_no_kernel_image )

  assert load_segmentation_model_module._cuda_is_actually_usable( ) is False
# ==============================================================================
def test_result_is_cached_across_calls( monkeypatch ):
  _reset_cuda_usable_cache()
  call_count = { "n": 0 }

  def _counting_is_available():
    call_count[ "n" ] += 1
    return False

  monkeypatch.setattr( torch.cuda, "is_available", _counting_is_available )

  load_segmentation_model_module._cuda_is_actually_usable( )
  load_segmentation_model_module._cuda_is_actually_usable( )

  assert call_count[ "n" ] == 1
