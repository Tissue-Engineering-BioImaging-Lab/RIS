
import cv2 as cv2 
import numpy as np

# ==============================================================================
def convert_to_8_bit( image_ ):

  image = cv2.convertScaleAbs( image_ )

  return image.astype( np.uint8 )

# ==============================================================================

if __name__ == "__main__":

  image = np.zeros( (100, 100), dtype=np.uint16)
  image[30:50, 30:50] = 65535.
  image[50:70, 50:70] = 65535.
  image[50:70, 30:50] = 65535.//2
  image[30:50, 50:70] = 65535.//2
  
  result = convert_to_8_bit( image )

  print( result.dtype )