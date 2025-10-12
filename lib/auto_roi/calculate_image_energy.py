
import skimage as ski
import numpy as np

def calculate_image_energy( window_ ):
  
  # ! What was in mind head when I implemented this ???
  # edges_x = ski.filters.sobel_h( window_ )
  # edges_y = ski.filters.sobel_v( window_ )

  # image_energy = np.sum( np.sqrt(edges_x**2 + edges_y**2) )
  # !
  
  image_energy = np.mean( window_**2 )
  
  return image_energy
  # ! Check if the definition is correct