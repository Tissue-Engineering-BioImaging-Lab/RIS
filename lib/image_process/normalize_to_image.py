import numpy as np

def normalize_to_uint8(image, low_pct=1, high_pct=99):
  
  """
  Percentile-clip then normalize to uint8.
  Ignores background outliers that would otherwise compress the signal range.
  """
  image = image.astype(np.float32)
  vmin = np.percentile(image, low_pct)
  vmax = np.percentile(image, high_pct)

  if vmax > vmin:
    image = (image - vmin) / (vmax - vmin)

  return (np.clip(image, 0, 1) * 254).astype(np.uint8)