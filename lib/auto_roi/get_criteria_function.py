
from lib.log import Logger
from os.path import basename
from lib.auto_roi.calculate_contrast_classic import calculate_contrast_classic
from lib.auto_roi.calculate_image_energy import calculate_image_energy
from lib.auto_roi.calculate_image_entropy import calculate_image_entropy
from lib.auto_roi.calculate_image_snr import calculate_image_snr
# ==============================================================================
# == Single source of truth for the criteria-name -> scoring-function mapping,
# == shared by calculate_auto_roi.py (sliding-window) and lib.ai_mode (segmen-
# == tation-guided) so both engines score candidate windows identically.
# ==============================================================================
def get_criteria_function( criteria_metric_ ):
  log = Logger.get_logger( )
  log.debug(f"Entering {basename(__file__)}")

  hashmap_arg_to_function = {
    # "glcm-homogenity" : calculate_glcm_homogenity,
    # "glcm-energy" : calculate_glcm_energy,
    # "glcm-entropy" : calculate_glcm_entropy,
    # "glcm-contrast" :  calculate_glcm_contrast,
    "signal-energy" : calculate_image_energy,
    "signal-entropy" : calculate_image_entropy,
    "signal-snr" : calculate_image_snr,
    "classic-contrast" : calculate_contrast_classic,
    # ** In case you forget again the classical constrast is the variance.
    # ** You keep forgeting that the variance is not being represented here,
    # ** but it is in the contrast.
    # ** And the energy is the mean of the power of the total signal.
  }

  return hashmap_arg_to_function.get( criteria_metric_, calculate_contrast_classic )
# ==============================================================================
