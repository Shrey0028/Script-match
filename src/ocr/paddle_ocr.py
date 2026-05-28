"""PaddleOCR wrapper for text extraction with Tesseract fallback."""

import numpy as np
from typing import List, Tuple, Optional
import cv2
from pathlib import Path

from ..utils.logger import setup_logger
from ..utils.constants import OCR_CONFIDENCE_THRESHOLD, PADDLE_OCR_LANG, PADDLE_OCR_USE_ANGLE_CLS
from ..utils.data_structures import OCRResult

logger = setup_logger(__name__)

try:
    from paddleocr import PaddleOCR
    PADDLE_AVAILABLE = True
except ImportError:
    logger.warning("PaddleOCR not available")
    PADDLE_AVAILABLE = False

try:
    import pytesseract
    TESSERACT_AVAILABLE = True
except ImportError:
    logger.warning("Tesseract not available")
    TESSERACT_AVAILABLE = False


class PaddleOCRExtractor:
    """Extract text from images using PaddleOCR with Tesseract fallback."""
    
    def __init__(self, use_angle_cls: bool = PADDLE_OCR_USE_ANGLE_CLS):
        """Initialize OCR extractor."""
        self.use_angle_cls = use_angle_cls
        self.paddle_ocr = None
        self.method = None
        
        if PADDLE_AVAILABLE:
            try:
                self.paddle_ocr = PaddleOCR(
                    use_angle_cls=use_angle_cls,
                    lang=PADDLE_OCR_LANG,
                    use_gpu=False  # CPU-only
                )
                self.method = "paddle"
                logger.info("PaddleOCR initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize PaddleOCR: {e}")
                if TESSERACT_AVAILABLE:
                    self.method = "tesseract"
                    logger.info("Falling back to Tesseract")
        elif TESSERACT_AVAILABLE:
            self.method = "tesseract"
            logger.info("Using Tesseract for OCR")
        else:
            raise RuntimeError("No OCR engine available (PaddleOCR or Tesseract required)")
    
    def extract_text(self, image: np.ndarray) -> List[OCRResult]:
        """
        Extract text and bounding boxes from image.
        
        Args:
            image: Input image (RGB format)
            
        Returns:
            List of OCRResult objects
        """
        if self.method == "paddle":
            return self._extract_with_paddle(image)
        elif self.method == "tesseract":
            return self._extract_with_tesseract(image)
        else:
            raise RuntimeError("No OCR method available")
    
    def _extract_with_paddle(self, image: np.ndarray) -> List[OCRResult]:
        """Extract text using PaddleOCR."""
        if self.paddle_ocr is None:
            raise RuntimeError("PaddleOCR not initialized")
        
        try:
            result = self.paddle_ocr.ocr(image, cls=self.use_angle_cls)
            
            ocr_results = []
            for idx, line in enumerate(result):
                if line is None:
                    continue
                for text_info in line:
                    bbox, (text, confidence) = text_info
                    
                    if confidence < OCR_CONFIDENCE_THRESHOLD:
                        logger.debug(f"Skipping low confidence text: {text} ({confidence})")
                        continue
                    
                    ocr_results.append(OCRResult(
                        text=text,
                        confidence=float(confidence),
                        bbox=np.array(bbox),
                        bbox_index=idx,
                        is_math_region=self._is_math_region(text)
                    ))
            
            logger.info(f"Extracted {len(ocr_results)} text regions from image")
            return ocr_results
            
        except Exception as e:
            logger.error(f"Error in PaddleOCR extraction: {e}")
            if TESSERACT_AVAILABLE:
                logger.info("Falling back to Tesseract")
                return self._extract_with_tesseract(image)
            raise
    
    def _extract_with_tesseract(self, image: np.ndarray) -> List[OCRResult]:
        """Extract text using Tesseract as fallback."""
        if not TESSERACT_AVAILABLE:
            raise RuntimeError("Tesseract not available")
        
        try:
            # Get detailed output
            data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
            
            ocr_results = []
            n_boxes = len(data['text'])
            
            for i in range(n_boxes):
                text = data['text'][i].strip()
                
                if not text:
                    continue
                
                confidence = int(data['conf'][i]) / 100.0
                if confidence < OCR_CONFIDENCE_THRESHOLD:
                    logger.debug(f"Skipping low confidence text: {text} ({confidence})")
                    continue
                
                x, y, w, h = data['left'][i], data['top'][i], data['width'][i], data['height'][i]
                bbox = np.array([
                    [x, y],
                    [x + w, y],
                    [x + w, y + h],
                    [x, y + h]
                ])
                
                ocr_results.append(OCRResult(
                    text=text,
                    confidence=confidence,
                    bbox=bbox,
                    bbox_index=i,
                    is_math_region=self._is_math_region(text)
                ))
            
            logger.info(f"Extracted {len(ocr_results)} text regions using Tesseract")
            return ocr_results
            
        except Exception as e:
            logger.error(f"Error in Tesseract extraction: {e}")
            raise
    
    @staticmethod
    def _is_math_region(text: str) -> bool:
        """Detect if text contains mathematical symbols or numbers."""
        math_indicators = set([
            '=', '+', '-', '*', '/', '√', '∫', '∑', 'x', 'y', 'z',
            '(', ')', '[', ']', '{', '}', '^', '_', '%', 'π', '∞',
            '≠', '≤', '≥', '<', '>', '≈', '~', '∈', '∉', '∪', '∩'
        ])
        return any(c.isdigit() or c in math_indicators for c in text)
