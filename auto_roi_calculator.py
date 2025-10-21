
from os.path import basename
from sys import exit
from sys import argv
from lib.gui import Auto_ROI_GUI_Window
from PyQt6.QtWidgets import QApplication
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
logfile_name = basename(__file__).split('.')[0]
Logger.configure( name_ = logfile_name, level_ = log_level_)
# ==============================================================================
# from git import Repo
# version = len( list( Repo(".").iter_commits( 'HEAD' ) ) )
version = 10
patched = 0
released = 1
# ==============================================================================
from datetime import datetime
__author__    = f"Guilherme Contesini dos Santos"
__copyright__ = f"Copyright (c) 2025 {__author__}"
__license__   = f"GLPv3"
__version__   = f"{released}.{patched}.{version}"
__email__     = f"gcontesini@gmail.com"
__status__    = f"under development"
__date__      = f"{datetime.now().strftime('%Y-%m-%d_%H-%M-%S_')}"
# ==============================================================================
def main():
  log = Logger.get_logger( )
  app = QApplication( argv )
  window = Auto_ROI_GUI_Window()
  window.show()
  exit( app.exec() )
# ==============================================================================
if __name__ == "__main__":
  
  main()