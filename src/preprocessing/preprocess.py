import cv2
import numpy as np

def preprocess_image(
    image_bgr: np.ndarray,
    resize_max_width: int = 1600,
    denoise: bool = True,
    thresholding: str = "otsu",
) -> np.ndarray:
    """
    Preprocess image for OCR: resize -> grayscale -> denoise -> threshold
    
    Args:
        image_bgr: Input image in BGR format (OpenCV default)
        resize_max_width: Maximum width to resize large images
        denoise: Apply bilateral filtering to reduce noise
        thresholding: Binarization method ('otsu' or 'adaptive')
        
    Returns:
        Preprocessed grayscale image ready for OCR
        
    Raises:
        ValueError: If image is invalid or thresholding method unknown
    """
    if image_bgr is None or image_bgr.size == 0:
        raise ValueError("Invalid input image: empty or None")
    
    if len(image_bgr.shape) < 2:
        raise ValueError(f"Invalid image dimensions: {image_bgr.shape}")
    
    # Resize if too large (speeds up processing)
    h, w = image_bgr.shape[:2]
    if w > resize_max_width:
        scale = resize_max_width / w
        image_bgr = cv2.resize(
            image_bgr, (int(w * scale), int(h * scale))
        )

    # Convert to grayscale
    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)

    if denoise:
        gray = cv2.bilateralFilter(gray, 9, 75, 75)

    if thresholding.lower() == "otsu":
        _, gray = cv2.threshold(
            gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
        )
    elif thresholding.lower() == "adaptive":
        gray = cv2.adaptiveThreshold(
            gray, 255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 31, 10
        )
    elif thresholding.lower() == "none":
        # Skip thresholding
        pass
    else:
        raise ValueError(f"Unknown thresholding method: {thresholding}. Use 'otsu', 'adaptive', or 'none'")

    return gray
