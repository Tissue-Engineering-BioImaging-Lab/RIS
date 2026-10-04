
import csv
import time
import pytest
from pathlib import Path
from lib.image_process import load_any_image
from lib.auto_roi import calculate_auto_roi
from lib.ai_mode import calculate_sam_auto_roi
# ==============================================================================
pytestmark = pytest.mark.slow
# ==============================================================================
TESTS_DIR = Path( __file__ ).resolve().parent
BENCHMARK_IMAGE = TESTS_DIR / "images" / "Snap-269-Airyscan-0001.tif"
REPORT_PATH = (
  TESTS_DIR.parent / "results" / "benchmark" / "classic_vs_ai_mode_comparison.csv"
)

CRITERIA = "classic-contrast"
WINDOW_SCALE = 0.25
NUMBER_SAMPLES = 5
RANK = "highest"
# ==============================================================================
def _mean( values ):
  return sum( values ) / len( values )
# ==============================================================================
def _median( values ):
  ordered = sorted( values )
  mid = len( ordered ) // 2
  if len( ordered ) % 2 == 0:
    return ( ordered[ mid - 1 ] + ordered[ mid ] ) / 2
  return ordered[ mid ]
# ==============================================================================
def test_classic_vs_ai_mode_runtime_and_score( tmp_path ):
  '''
  Real, measured comparison between SARIS-classic (sliding-window) and
  SARIS-AI-mode (segmentation-guided) on the same real fixture image: wall-
  clock time and the criteria score of the final selected ROIs for each
  engine. device="cpu" is forced for AI-mode - this machine's GPU only has
  2 GB VRAM, well below the ~2.9 GB micro-sam's vit_b_lm AIS mode is known
  to need, so CPU avoids a CUDA OOM.

  Not a claim that one engine is "better" - SARIS-SAM's own benchmarking
  found the ranking is image-content-dependent and does not generalize from
  a single image (see SARIS-SAM/CLAUDE.md §9). This is one real, honestly-
  measured data point, persisted to results/benchmark/ for the record.
  '''
  image = load_any_image( str( BENCHMARK_IMAGE ) )

  base_params = {
    "criteria": CRITERIA,
    "window_scale": WINDOW_SCALE,
    "number_samples": NUMBER_SAMPLES,
    "rank": RANK,
    "mode": "fluorescent",
  }

  classic_start = time.perf_counter()
  classic_result = calculate_auto_roi(
    image, base_params, str( tmp_path / "classic" / "snap-269-0001" )
  )
  classic_seconds = time.perf_counter() - classic_start

  ai_params = base_params | { "device": "cpu" }
  ai_start = time.perf_counter()
  ai_result = calculate_sam_auto_roi(
    image, ai_params, str( tmp_path / "ai_mode" / "snap-269-0001" )
  )
  ai_seconds = time.perf_counter() - ai_start

  # The ROI-count guarantee, re-verified on a real (non-cropped) image.
  assert len( ai_result ) == NUMBER_SAMPLES
  assert len( classic_result ) == NUMBER_SAMPLES

  classic_scores = [ value[0] for value in classic_result.values() ]
  ai_scores = [ value[0] for value in ai_result.values() ]

  rows = [
    {
      "engine": "classic",
      "wall_clock_seconds": f"{classic_seconds:.3f}",
      "roi_count": len( classic_result ),
      "mean_criteria_score": f"{_mean( classic_scores ):.4f}",
      "median_criteria_score": f"{_median( classic_scores ):.4f}",
    },
    {
      "engine": "ai-mode",
      "wall_clock_seconds": f"{ai_seconds:.3f}",
      "roi_count": len( ai_result ),
      "mean_criteria_score": f"{_mean( ai_scores ):.4f}",
      "median_criteria_score": f"{_median( ai_scores ):.4f}",
    },
  ]

  REPORT_PATH.parent.mkdir( parents = True, exist_ok = True )
  with open( REPORT_PATH, "w", newline = "" ) as file:
    writer = csv.DictWriter(
      file,
      fieldnames = [
        "engine", "wall_clock_seconds", "roi_count",
        "mean_criteria_score", "median_criteria_score",
      ],
    )
    writer.writeheader()
    writer.writerows( rows )

  print( f"\nBenchmark image: {BENCHMARK_IMAGE.name}" )
  print( f"Config: criteria={CRITERIA}, window_scale={WINDOW_SCALE}, number_samples={NUMBER_SAMPLES}, rank={RANK}" )
  for row in rows:
    print( row )
  print( f"Report written to {REPORT_PATH}" )
