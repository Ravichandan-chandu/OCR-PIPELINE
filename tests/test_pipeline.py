"""
Unit tests for OCR Pipeline components.

To run tests:
    pytest tests/

To install pytest:
    pip install pytest
"""

import os
import tempfile
import numpy as np
import cv2
from src.preprocessing.preprocess import preprocess_image
from src.ingestion.file_scanner import scan_input_dir
from src.utils.config_loader import load_config


class TestPreprocessing:
    """Test image preprocessing functions."""
    
    def test_preprocess_valid_image(self):
        """Test preprocessing with valid image."""
        # Create dummy image
        image = np.ones((100, 100, 3), dtype=np.uint8) * 255
        result = preprocess_image(image, resize_max_width=1600, denoise=True, thresholding="otsu")
        
        assert result is not None
        assert len(result.shape) == 2  # Grayscale
        assert result.shape[0] == 100
    
    def test_preprocess_invalid_threshold(self):
        """Test preprocessing with invalid thresholding method."""
        image = np.ones((100, 100, 3), dtype=np.uint8) * 255
        
        try:
            preprocess_image(image, thresholding="invalid_method")
            assert False, "Should raise ValueError"
        except ValueError as e:
            assert "Unknown thresholding method" in str(e)


class TestFileScanner:
    """Test file scanning functionality."""
    
    def test_scan_empty_directory(self):
        """Test scanning empty directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            files, skipped = scan_input_dir(tmpdir, max_files=50)
            assert len(files) == 0
            assert len(skipped) == 0
    
    def test_scan_with_images(self):
        """Test scanning directory with valid images."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create dummy image file
            img_path = os.path.join(tmpdir, "test.png")
            img = np.ones((100, 100, 3), dtype=np.uint8) * 255
            cv2.imwrite(img_path, img)
            
            files, skipped = scan_input_dir(tmpdir, max_files=50)
            assert len(files) == 1
            assert files[0] == img_path
    
    def test_scan_nonexistent_directory(self):
        """Test scanning non-existent directory."""
        try:
            scan_input_dir("/nonexistent/path", max_files=50)
            assert False, "Should raise FileNotFoundError"
        except FileNotFoundError:
            pass


class TestConfigLoader:
    """Test configuration loading."""
    
    def test_load_valid_config(self):
        """Test loading valid config file."""
        cfg = load_config("config/config.yaml")
        assert isinstance(cfg, dict)
        assert "paths" in cfg
        assert "ocr" in cfg
        assert "preprocessing" in cfg
    
    def test_load_nonexistent_config(self):
        """Test loading non-existent config."""
        try:
            load_config("nonexistent.yaml")
            assert False, "Should raise FileNotFoundError"
        except FileNotFoundError:
            pass


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])
