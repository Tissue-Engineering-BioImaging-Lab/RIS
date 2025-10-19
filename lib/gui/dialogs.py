
import lib as lib
from PyQt6.QtWidgets import QFileDialog

# ==============================================================================
class File_Dialog_Handler:
  
  # @staticmethod
  # def select_image( parent_ ):
  #   file_path, _ = QFileDialog.getOpenFileName(
  #     parent_,
  #     "Select Input Image",
  #     "",
  #     lib.gui.constants.FileConstants.IMAGE_FILTER
  #   )
  #   return file_path if file_path else None

  @staticmethod
  def select_input_folder( parent_ ):
    folder_path = QFileDialog.getExistingDirectory(
      parent_,
      "Select Input Folder",
      ""
    )
    return folder_path if folder_path else None

  @staticmethod
  def select_ouput_folder( parent_ ):
    folder_path = QFileDialog.getExistingDirectory(
      parent_,
      "Select Output Folder",
      ""
    )
    return folder_path if folder_path else None

