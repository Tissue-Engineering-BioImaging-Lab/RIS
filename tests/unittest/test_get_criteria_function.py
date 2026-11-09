
from lib.auto_roi import get_criteria_function
from lib.auto_roi.calculate_contrast_classic import calculate_contrast_classic
from lib.auto_roi.calculate_image_energy import calculate_image_energy
from lib.auto_roi.calculate_image_entropy import calculate_image_entropy
from lib.auto_roi.calculate_image_snr import calculate_image_snr
# ==============================================================================
def test_known_criteria_map_to_expected_functions():
  assert get_criteria_function( "classic-contrast" ) is calculate_contrast_classic
  assert get_criteria_function( "signal-energy" ) is calculate_image_energy
  assert get_criteria_function( "signal-entropy" ) is calculate_image_entropy
  assert get_criteria_function( "signal-snr" ) is calculate_image_snr
# ==============================================================================
def test_unknown_criteria_falls_back_to_classic_contrast():
  assert get_criteria_function( "not-a-real-criteria" ) is calculate_contrast_classic
