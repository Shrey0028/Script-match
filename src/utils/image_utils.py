"""Image processing utilities."""

import cv2
import numpy as np
from pathlib import Path
from typing import Tuple, Union
from io import BytesIO
from PIL import Image

def load_image(image_path: Union[str, Path, BytesIO]) -> np.ndarray:
    """Load image from file path or BytesIO object."""
    try:
        # Handle BytesIO objects
        if isinstance(image_path, BytesIO):
            image_path.seek(0)
            image = Image.open(image_path)
            # Convert PIL image to numpy array (RGB format)
            image_array = np.array(image.convert('RGB'))
            return image_array
        
        # Handle file paths
        image = cv2.imread(str(image_path))
        if image is None:
            raise ValueError(f"Could not load image from {image_path}")
        return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    except Exception as e:
        raise ValueError(f"Could not load image from {image_path}: {str(e)}")

def save_image(image: np.ndarray, output_path: Union[str, Path]) -> None:
    """Save image to file."""
    image_bgr = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
    cv2.imwrite(str(output_path), image_bgr)

def resize_image(
    image: np.ndarray, 
    max_size: Tuple[int, int] = (2048, 2048)
) -> np.ndarray:
    """Resize image to fit max_size while preserving aspect ratio."""
    h, w = image.shape[:2]
    max_h, max_w = max_size
    
    if h > max_h or w > max_w:
        scale = min(max_h / h, max_w / w)
        new_h = int(h * scale)
        new_w = int(w * scale)
        return cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)
    
    return image

def get_image_size(image: np.ndarray) -> Tuple[int, int]:
    """Get image dimensions (height, width)."""
    return image.shape[:1]

def draw_bbox(
    image: np.ndarray,
    bbox: np.ndarray,
    color: Tuple[int, int, int] = (0, 255, 0),
    thickness: int = 2
) -> np.ndarray:
    """Draw bounding box on image."""
    image_copy = image.copy()
    # Convert bbox to integer coordinates
    pts = bbox.astype(np.int32)
    cv2.polylines(image_copy, [pts], True, color, thickness)
    return image_copy

def draw_text(
    image: np.ndarray,
    text: str,
    position: Tuple[int, int],
    color: Tuple[int, int, int] = (255, 255, 255),
    font_size: float = 0.6,
    thickness: int = 1
) -> np.ndarray:
    """Draw text on image."""
    image_copy = image.copy()
    cv2.putText(
        image_copy, text, position,
        cv2.FONT_HERSHEY_SIMPLEX,
        font_size, color, thickness
    )
    return image_copy
