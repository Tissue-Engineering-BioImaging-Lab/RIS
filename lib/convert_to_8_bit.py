
import numpy as np

# //                                                                            
def convert_to_8_bit( image_ ):

  perc_1 = np.percentile(image_, 1)
  perc_99 = np.percentile(image_, 99)
  image = np.clip((image_ - perc_1) * 255 / (perc_99 - perc_1), 0, 255).astype(np.uint8)

  return image

# //                                                                            

if __name__ == "__main__":

  image = np.zeros( (100, 100), dtype=np.uint16)
  image[30:50, 30:50] = 65535.
  image[50:70, 50:70] = 65535.
  image[50:70, 30:50] = 65535.//2
  image[30:50, 50:70] = 65535.//2

  print( image.dtype )

  result = convert_to_8_bit( image )

  print( result.dtype )