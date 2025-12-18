import os
import platform
from typing import Dict, Any

import pytesseract
from pytesseract import Output

# Auto-detect Tesseract path based on OS
def _setup_tesseract_path():
    """Configure Tesseract executable path based on the operating system."""
    system = platform.system()
    
    # Check env variable first (allows user override)
    if os.environ.get("TESSERACT_CMD"):
        pytesseract.pytesseract.tesseract_cmd = os.environ["TESSERACT_CMD"]
        return
    
    # Windows default paths
    if system == "Windows":
        common_paths = [
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        ]
        for path in common_paths:
            if os.path.exists(path):
                pytesseract.pytesseract.tesseract_cmd = path
                return
    
    # macOS/Linux - assume it's in PATH (installed via brew/apt)
    # If not in PATH, user should set TESSERACT_CMD environment variable

_setup_tesseract_path()


def run_tesseract(image_gray, lang: str = "eng", psm: int = 6, oem: int = 3) -> Dict[str, Any]:
    """
    Returns word-level OCR results (text, confidence, bounding boxes) using Tesseract.
    """
    config = f"--oem {oem} --psm {psm}"
    data = pytesseract.image_to_data(
        image_gray,
        lang=lang,
        config=config,
        output_type=Output.DICT
    )
    return data


def build_text(data: Dict[str, Any], min_conf: int = 40) -> Dict[str, Any]:
    """
    Convert Tesseract output into structured OCR results.
    Returns dict with:
      - tokens: word-level tokens with bbox + confidence
      - raw_text: all detected words
      - filtered_text: only high-confidence words
    """
    tokens = []
    all_words = []
    kept_words = []

    # Handle empty/invalid data
    if not data or "text" not in data:
        return {"tokens": [], "raw_text": "", "filtered_text": ""}

    n = len(data.get("text", []))

    for i in range(n):
        word = (data["text"][i] or "").strip()
        if not word:
            continue

        all_words.append(word)

        # Parse confidence score (sometimes Tesseract returns -1)
        try:
            conf = int(float(data["conf"][i]))
        except Exception:
            conf = -1

        token = {
            "text": word,
            "conf": conf,
            "bbox": {
                "x": int(data.get("left", [0] * n)[i]),
                "y": int(data.get("top", [0] * n)[i]),
                "w": int(data.get("width", [0] * n)[i]),
                "h": int(data.get("height", [0] * n)[i]),
            },
            "line_num": int(data.get("line_num", [0] * n)[i]),
            "block_num": int(data.get("block_num", [0] * n)[i]),
            "par_num": int(data.get("par_num", [0] * n)[i]),
        }

        tokens.append(token)

        if conf >= min_conf:
            kept_words.append(word)

    return {
        "tokens": tokens,
        "raw_text": " ".join(all_words),
        "filtered_text": " ".join(kept_words),
    }
