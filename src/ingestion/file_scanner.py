import os
from typing import List, Tuple

SUPPORTED_EXT = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"}

def scan_input_dir(input_dir: str, max_files: int = 200) -> Tuple[List[str], List[str]]:
    """
    Scan directory for supported image files.
    
    Args:
        input_dir: Path to directory containing images
        max_files: Maximum number of files to process
        
    Returns:
        Tuple containing:
        - files: List of valid image file paths
        - skipped: List of filenames with unsupported extensions
        
    Raises:
        FileNotFoundError: If input directory doesn't exist
    """
    if not os.path.isdir(input_dir):
        raise FileNotFoundError(f"Input directory not found: {input_dir}")

    files: List[str] = []
    skipped: List[str] = []

    for name in sorted(os.listdir(input_dir)):
        path = os.path.join(input_dir, name)
        if not os.path.isfile(path):
            continue

        ext = os.path.splitext(name.lower())[1]
        if ext in SUPPORTED_EXT:
            files.append(path)
        else:
            skipped.append(name)

        if len(files) >= max_files:
            break

    return files, skipped
