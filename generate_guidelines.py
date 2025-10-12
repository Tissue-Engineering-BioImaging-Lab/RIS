
from calendar import c
import numpy as np
import matplotlib.pyplot as plt
# ==============================================================================
def generate_guideline_plots( ):

  cell_body = [(4, 5.5)]
  nucleus = [(2, 2.5)]
  mitochondria = [(0.25, 1.0)]
  cell_membrane = [(1, 1.5)]
  collage_fibres = [(0.5, 1.5)]
  collagen_texture = [(1, 1.5)]

  fig, ax = plt.subplots(figsize=(9, 2), dpi=300)
  ax.broken_barh( cell_body, (-0.2, 0.4), color="red", alpha=0.4)
  ax.broken_barh( nucleus, (0.8, 0.4), color="darkblue", alpha=0.4)
  ax.broken_barh( mitochondria, (1.8, 0.4), color="blue", alpha=0.4)
  ax.broken_barh( cell_membrane, (2.8, 0.4), color="magenta", alpha=0.4)
  ax.broken_barh( collage_fibres, (3.8, 0.4), color="orange", alpha=0.4)
  ax.broken_barh( collagen_texture, (4.8, 0.4), color="green", alpha=0.4)
  
  ax.set_xlabel("Structure")
  ax.set_ylabel("µm")
  
  ax.text( 3, 1.04, "Guidelines for resource usage", ha="center", va="center", size=4 )
  ax.set_xlim(0, 10)
  ax.set_xticks(
    range(10),
    labels=["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"],
    size=4
  )
  
  ax.set_yticks(
    range(6),
    labels = ["Cell-Body", "Nucleus", "Mitochondria", "Cell Membraine", "Collagen Fibers", "Collagen Structures"],
    size=4
  )
  ax.invert_yaxis()
  ax.set_title("Resource usage")
  plt.tight_layout()
  plt.show()
# ==============================================================================
if __name__ == "__main__":
  generate_guideline_plots()