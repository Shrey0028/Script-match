"""Unit tests for OCR module."""

import pytest
import numpy as np
from pathlib import Path

try:
    from src.ocr.paddle_ocr import PaddleOCRExtractor
    from src.utils.data_structures import OCRResult
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False


@pytest.mark.skipif(not OCR_AVAILABLE, reason="OCR dependencies not available")
class TestOCRExtractor:
    """Test OCR extraction."""
    
    @pytest.fixture
    def ocr_extractor(self):
        """Create OCR extractor."""
        return PaddleOCRExtractor()
    
    @pytest.fixture
    def sample_image(self):
        """Create a simple test image with text."""
        # Create a white image with text
        import cv2
        image = np.ones((100, 200, 3), dtype=np.uint8) * 255
        cv2.putText(image, "test", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    
    def test_extractor_initialization(self, ocr_extractor):
        """Test OCR extractor initialization."""
        assert ocr_extractor is not None
        assert ocr_extractor.method is not None
        assert ocr_extractor.method in ["paddle", "tesseract"]
    
    def test_math_region_detection(self):
        """Test math region detection."""
        extractor = PaddleOCRExtractor()
        
        # Test math symbols
        assert extractor._is_math_region("x + y = 5")
        assert extractor._is_math_region("√(x) = 2")
        assert extractor._is_math_region("∫ 2x dx")
        
        # Test non-math text
        assert not extractor._is_math_region("hello world")


class TestOCRResult:
    """Test OCR result data structure."""
    
    def test_ocr_result_creation(self):
        """Test OCR result creation."""
        bbox = np.array([[0, 0], [10, 0], [10, 10], [0, 10]])
        result = OCRResult(
            text="test",
            confidence=0.95,
            bbox=bbox,
            is_math_region=False
        )
        
        assert result.text == "test"
        assert result.confidence == 0.95
        assert not result.is_math_region
    
    def test_ocr_result_to_dict(self):
        """Test OCR result serialization."""
        bbox = np.array([[0, 0], [10, 0], [10, 10], [0, 10]])
        result = OCRResult(
            text="test",
            confidence=0.95,
            bbox=bbox,
            is_math_region=False
        )
        
        result_dict = result.to_dict()
        assert result_dict['text'] == "test"
        assert result_dict['confidence'] == 0.95
        assert isinstance(result_dict['bbox'], list)
