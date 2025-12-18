"""OCR processing module."""

from .tesseract_engine import run_tesseract, build_text

__all__ = ["run_tesseract", "build_text"]
