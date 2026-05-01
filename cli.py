import os as os
import lib as lib
import numpy as np
import tqdm as tqdm
import multiprocessing as mp
# ==============================================================================
RESULTS_FOLDER = "./results/stats"
# ==============================================================================
from argparse import ArgumentParser
import logging as logging
parser = ArgumentParser( description="Log Level" )
parser.add_argument(
  '--log',
  type = str,
  choices = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'],
  default = 'WARNING',
  help = "Set log level output to console"
)
args = parser.parse_args()
log_level_ = getattr( logging, args.log.upper(), logging.WARNING )
# ==============================================================================
from lib.log import Logger
logfile_name = os.path.basename(__file__).split('.')[0]
Logger.configure( name_ = logfile_name, level_ = log_level_)
# ==============================================================================
version = 1
released = 0
patched = 0
# ==============================================================================
import datetime as dt
__author__    = f"Guilherme Contesini dos Santos"
__copyright__ = f"Copyright (c) 2025 {__author__}"
__license__   = f"GLPv3"
__version__   = f"{released}.{patched}.{version}"
__email__     = f"gcontesini@gmail.com"
__status__    = f"under development"
__date__      = f"{dt.datetime.now().strftime('%Y-%m-%d_%H-%M-%S_')}"
# ==============================================================================
def debug( ) :
  log = Logger.get_logger( )
  file = "../01_image_datasets/x0_INTEGRATION_TEST/R1_ATCC_72h_GLS3_63x_ROI3-Airyscan Processing-03- C=2.tif"
  image = lib.image_process.load_any_image( file )
  file_name = file.split("/")[-1].split(".")[0]
  output_filename_ = os.path.join(
    "results",
    "simulation",
    file_name
  )
  
  criteria = "classic-contrast"
  rank = "highest"
  imaging_mode = 'fluorescent'
  
  window_scale = 0.25
  jump_step = 0.025
  
  args_dict = {
    "criteria": criteria,
    "window_scale": window_scale,
    "jump_step": jump_step,
    "number_samples": 5,
    "rank": rank,
    "mode": imaging_mode
  }

  log.info( f"Processing {file}." )
  
  lib.auto_roi.calculate_auto_roi( image, args_dict, output_filename_ )
# ==============================================================================
def single_run(
    dataset_folders,
    criterias,
    jump_step
  ):
  
  log = Logger.get_logger()
  
  total_files = sum(len(os.listdir(dataset)) for dataset in dataset_folders)
  
  for dataset in tqdm.tqdm(dataset_folders, desc="Datasets", position=0):
    files = [
      file for file in os.listdir(dataset)
      if file.lower().endswith(('.tif', '.tiff', '.png', '.jpg', '.jpeg'))
    ]
    
    for file in tqdm.tqdm(files, desc="Files", position=1, leave=False):
      path_to_file = f"{dataset}{file}"
      
      for criteria in tqdm.tqdm(criterias, desc="Criterias", position=2, leave=False):
        rank = "highest"
        imaging_mode = 'fluorescent'
        path_to_file = os.path.join(dataset, file)
        image = lib.image_process.load_any_image(path_to_file)
        output_filename = os.path.join("results/", file.split(".")[0])
        
        # window_scales = [0.02,0.04,0.08,0.16,0.32]
        # window_scales = [0.32]
        window_scales = [0.08]
        for window_scale in tqdm.tqdm(window_scales, desc="Window scales", position=3, leave=False):
          args_dict = {
            "criteria": criteria,
            "window_scale": window_scale,
            "jump_step": jump_step,
            "number_samples": 5,
            "rank": rank,
            "mode": imaging_mode
          }
          
          lib.auto_roi.calculate_auto_roi(image, args_dict, output_filename)
# ==============================================================================
def parallel_process( args_ ):
  log = Logger.get_logger( )
  folder, file, criteria, jump_step = args_
  rank = "highest"
  imaging_mode = 'fluorescent'
  
  path_to_file = os.path.join( folder, file )
  image = lib.image_process.load_any_image( path_to_file )

  log.info( f"Processing {file}." )
  output_filename = os.path.join("results/", os.path.splitext(file)[0] )
  
  range_ = [0.08]
  
  # range_ = [0.3]
  
  for window_scale in range_:
    args_dict = {
      "criteria": criteria,
      "window_scale": window_scale,
      "jump_step": jump_step,
      "number_samples": 5,
      "rank": rank,
      "mode": imaging_mode
    }
    lib.auto_roi.calculate_auto_roi(image, args_dict, output_filename)

  return None
# ==============================================================================
def parallel_run( dataset_folders, criterias, jump_step ):
  log = Logger.get_logger( )
  
  tasks = []
  for folder in dataset_folders:
    for file in os.listdir( folder ):
      for criteria in criterias:
        tasks.append( (folder, file, criteria, jump_step) )
  
  percetage_treads = 0.5
  num_treads = os.cpu_count()
  treads_to_use = int( num_treads * percetage_treads ) if num_treads != None else 1

  with mp.Pool( processes= treads_to_use ) as pool:
    list(
      tqdm.tqdm(
        pool.imap_unordered(
          parallel_process,
          tasks
        ),
        total = len( tasks ),
        leave = False
      )
    )
# ==============================================================================
def main():
  log = Logger.get_logger( )
  # malak_dapi_folder = "../00_image_datasets/malak_dataset/DAPI/"
  # malak_mtdr_folder = "../00_image_datasets/tunde_dataset/MTDR/"
  # tunde_phalloidin_folder = "../00_image_datasets/tunde_dataset/Phalloidin/"
  # synthetic_folder = "../00_image_datasets/synthetic_images/to_paper/"
  # synthetic_shell_folder = "../01_image_datasets/synthetic_images/shell/"
  # synthetic_2_folder = "../00_image_datasets/synthetic_images/large_patches/"
  # nadia_20x_folder = "../00_image_datasets/nadia_shg/Images_savaged_Nadia/"
  # henrique_bf = "../00_image_datasets/henrique_brightfield/"
  # amulya_shg = "../00_image_datasets/amulya_shg/TIF/"
  # new_cytoskeleton = "../01_image_datasets/new_cytoskeleton/" 
  # new_collagen_ecm = './../01_image_datasets/synthetic_images/to_paper'
  # final_img = "../01_image_datasets/proc_auto_roi/"
  # synthetic_actin = '../01_image_datasets/synthetic actin-fibre/'
  
  # standard_test_dataset = '../01_image_datasets/x0_INTEGRATION_TEST/'
  base_path = '../x4_SARIS_observer_assessment/contesini_saris-protocol-images/datasets'
  dataset_1_real = f'{base_path}/dataset_1/real_images/'
  dataset_1_synthetic =  f'{base_path}/dataset_1/synthetic_images/'
  dataset_2_real = f'{base_path}/dataset_2/real_images/'
  dataset_2_synthetic =  f'{base_path}/dataset_2/synthetic_images/'
  dataset_3_real = f'{base_path}/dataset_3/real_images/'
  dataset_3_synthetic =  f'{base_path}/dataset_3/synthetic_images/'
  dataset_renata = "/home/contesini/x2_research/x4_SARIS_observer_assessment/contesini_saris-protocol-images/datasets/dataset_renata"
  
  dataset_folders = [
    # os.path.join( dataset_renata,'dataset_1/' ),
    os.path.join( dataset_renata,'dataset_2/' ),
    # os.path.join( dataset_renata,'dataset_3/' ),
    # os.path.join( dataset_renata,'dataset_4/' ),
    os.path.join( dataset_renata,'dataset_5/' ),
    # os.path.join( dataset_renata,'dataset_6/' ),
    # os.path.join( dataset_renata,'dataset_7/' ),
    os.path.join( dataset_renata,'dataset_8/' ),
    # os.path.join( dataset_renata,'dataset_9/' ),
    # os.path.join( dataset_renata,'dataset_10/' ),
    os.path.join( dataset_renata,'dataset_11/' ),
    # os.path.join( dataset_renata,'dataset_12/' ),
    # os.path.join( dataset_renata,'dataset_13/' ),
    os.path.join( dataset_renata,'dataset_14/' ),
    # os.path.join( dataset_renata,'dataset_15/' ),
    # os.path.join( dataset_renata,'dataset_16/' ),
    os.path.join( dataset_renata,'dataset_17/' ),
    # os.path.join( dataset_renata,'dataset_18/' ),
  ]
  # print(dataset_folders)
  # exit(0)
  criterias = [
    # "classic-contrast",
    "signal-entropy",
    # "signal-energy",
  ]
  
  jump_step = 0.06
  # ============================================================================
  # log.debug("Calling debug run!")
  # debug()
  # ============================================================================ Single-process
  # log.debug("Calling single run!")
  # single_run( dataset_folders, criterias, jump_step )
  # ============================================================================ Multi-process
  log.debug("Calling parallel run!")
  parallel_run( dataset_folders, criterias, jump_step )
# ==============================================================================
# == Unit test
if __name__ == "__main__":
  main()
