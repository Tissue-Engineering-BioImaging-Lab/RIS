
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors

# ==============================================================================
def generate_pdf( metadata_, output_filename_="output.pdf",):
  """
  Convert a Python dictionary to a PDF file.
  """
  title="Dictionary Data"

  doc = SimpleDocTemplate(output_filename_, pagesize=letter)
  story = []
  styles = getSampleStyleSheet()
  
  
  title_style = ParagraphStyle(
    'CustomTitle',
    parent=styles['Heading1'],
    fontSize=24,
    textColor=colors.HexColor('#2C3E50'),
    spaceAfter=30
  )
  story.append(Paragraph(title, title_style))
  story.append(Spacer(1, 0.2*inch))
  
  def format_dict(d, level=0):
    for key, value in d.items():
      
      indent = "&nbsp;" * (level * 8)
      
      if isinstance(value, dict):
        
        story.append(Paragraph(
          f"{indent}<b>{key}:</b>",
          styles['Normal']
        ))
        story.append(Spacer(1, 0.1*inch))
        format_dict(value, level + 1)
      elif isinstance(value, list):

        story.append(Paragraph(
          f"{indent}<b>{key}:</b>",
          styles['Normal']
        ))
        
        for i, item in enumerate(value):
          if isinstance(item, dict):
            story.append(Paragraph(
              f"{indent}&nbsp;&nbsp;&nbsp;&nbsp;Item {i+1}:",
              styles['Normal']
            ))
            format_dict(item, level + 2)
          else:
            story.append(Paragraph(
              f"{indent}&nbsp;&nbsp;&nbsp;&nbsp;• {item}",
              styles['Normal']
            ))
        story.append(Spacer(1, 0.1*inch))
      else:
        story.append(Paragraph(
          f"{indent}<b>{key}:</b> {value}",
          styles['Normal']
        ))
        story.append(Spacer(1, 0.1*inch))
  
  format_dict(metadata_)
  
  doc.build(story)
# ==============================================================================