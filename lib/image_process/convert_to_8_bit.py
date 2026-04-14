
from numpy import (
  uint8,
  uint16,
  uint32,
  uint64,
  float32,
  float64,
  asarray,
)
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
    
  
  image = asarray(image_)
    
  if image.dtype == uint8:
  
    assert image.dtype == uint8
    assert image.min() >= 0 and image.max() <= 255, "improper range converting"
  
    return image
  
  if image.dtype in [float32, float64]:
    
    normalized = 1-(image - image.min()) / (image.max() - image.min())
    converted_image = (normalized * 255).round().astype( uint8 )
  
    assert converted_image.dtype == uint8
    assert converted_image.min() >= 0 and converted_image.max() <= 255, "improper range converting"
  
    return (converted_image * 255).round().astype( uint8 )
  

# ==============================================================================

if __name__ == "__main__":
  
  from numpy import zeros
  
  image = zeros( (100, 100), dtype=uint16)
  image[30:50, 30:50] = 65535.
  image[50:70, 50:70] = 65535.
  image[50:70, 30:50] = 65535.//2
  image[30:50, 50:70] = 65535.//2
  
  result = convert_to_8_bit( image )