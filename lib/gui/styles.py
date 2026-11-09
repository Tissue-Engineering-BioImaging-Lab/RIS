
# ==============================================================================
class Style_Sheets:
  
  LOGO = """
    QLabel {
      font-size: 26px;
      font-weight: bold;
      color: #0000cc;
      background-color: #ffffff;
      border-radius: 5px;
      padding: 4px;
    }
  """

  MODE_ICON_BUTTON = """
    QToolButton {
      background-color: #ffffff;
      border: 2px solid #cccccc;
      border-radius: 6px;
      padding: 6px;
    }
    QToolButton:hover {
      border: 2px solid #7f8fd6;
    }
    QToolButton:checked {
      border: 3px solid #0000cc;
    }
  """
  
  START_BUTTON = """
    QPushButton {
      background-color: #27ae60;
      color: white;
      font-weight: bold;
      padding: 10px 30px;
      border-radius: 5px;
    }
    QPushButton:hover {
      background-color: #2ecc71;
    }
  """
  
  EXIT_BUTTON = """
    QPushButton {
      background-color: #e74c3c;
      color: white;
      font-weight: bold;
      padding: 10px 30px;
      border-radius: 5px;
    }
    QPushButton:hover {
      background-color: #c0392b;
    }
  """
  
  ABORT_BUTTON = """
    QPushButton {
      background-color: #dc3545;
      color: white;
      border: none;
      padding: 6px 12px;
      font-size: 11px;
      font-weight: bold;
      border-radius: 4px;
      max-width: 150px;
    }
    QPushButton:hover {
      background-color: #c82333;
    }
    QPushButton:pressed {
      background-color: #bd2130;
    }
  """ 
  
  FILE_LABEL_UNSELECTED = "color: #cccccc;"
  FILE_LABEL_SELECTED = "color: #cccccc;"
