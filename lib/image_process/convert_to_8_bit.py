
import numpy as np

# ==============================================================================
def convert_to_8_bit( image_ ):

  """
  Convert any image array to np.uint8 format (8-bit).
  
  Args:
    image (np.ndarray): Input image array of any dtype
    
  Returns:
    np.ndarray: Image converted to np.uint8 format
  """
  # ! For some reason this method is bleaching the images
  # image = cv2.convertScaleAbs( image_ )

  if image_ is None:
    raise ValueError("Input image is None")
  
  image = np.asarray(image_)
  
  if image.dtype == np.uint8:
    return image.copy()
  
  if image.dtype in [np.float32, np.float64]:
    if image.max() <= 1.0 and image.min() >= 0.0:
      return (image * 255).astype(np.uint8)
    else:
      # Normalize to [0, 1] then scale to [0, 255]
      normalized = (image - image.min()) / (image.max() - image.min())
      return (normalized * 255).astype(np.uint8)
  
  if image.min() < 0 or image.max() > 255:
    normalized = (image - image.min()) / (image.max() - image.min())
    return (normalized * 255).astype(np.uint8)
  else:
    return np.clip(image, 0, 255).astype(np.uint8)

  # return image.astype( np.uint8 )

# ==============================================================================

if __name__ == "__main__":

  image = np.zeros( (100, 100), dtype=np.uint16)
  image[30:50, 30:50] = 65535.
  image[50:70, 50:70] = 65535.
  image[50:70, 30:50] = 65535.//2
  image[30:50, 50:70] = 65535.//2
  
  result = convert_to_8_bit( image )

  print( result.dtype )