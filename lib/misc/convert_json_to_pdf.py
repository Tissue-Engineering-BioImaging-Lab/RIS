
from json import dumps
from fpdf import (
  FPDF,
)
# ==============================================================================
def convert_json_to_pdf( metadata_dict_, output_filename_="output_json.pdf"):
  """
  Convert python-dictionary to PDF, and generate report.
  """
  pdf = FPDF()
  pdf.add_page()
  pdf.set_font("Courier", size=10)
  json_str = dumps( metadata_dict_, indent=2 )
  pdf.set_font("Arial", "B", 16)
  pdf.cell(0, 10, "Dictionary Data (JSON Format)", ln=True, align="C")
  pdf.ln(5)
  pdf.set_font("Courier", size=9)
  
  for line in json_str.split('\n'):
    pdf.cell(0, 5, line, ln=True)
  
  pdf.output( output_filename_ )
# ==============================================================================  