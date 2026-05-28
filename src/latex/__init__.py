"""LaTeX extraction from math regions."""

import numpy as np
from typing import Optional, List
from pathlib import Path

from ..utils.logger import setup_logger
from ..utils.data_structures import LaTeXResult, OCRResult

logger = setup_logger(__name__)

try:
    from PIL import Image
    PILTORCH_AVAILABLE = True
except ImportError:
    PILTORCH_AVAILABLE = False
    logger.warning("PIL not available for pix2tex")


class LaTeXExtractor:
    """Extract LaTeX from math regions."""
    
    def __init__(self, model_path: Optional[str] = None):
        """
        Initialize LaTeX extractor.
        
        Args:
            model_path: Path to pix2tex model weights (optional)
        """
        self.model = None
        self.model_path = model_path
        self._initialize_model()
    
    def _initialize_model(self):
        """Initialize pix2tex model."""
        try:
            # Lazy import to avoid circular dependencies
            import torch
            from pix2tex.models import get_model
            
            if self.model_path and Path(self.model_path).exists():
                self.model = get_model(checkpoint=self.model_path)
                logger.info(f"Loaded pix2tex model from {self.model_path}")
            else:
                # Try to download default model
                try:
                    self.model = get_model()
                    logger.info("Loaded default pix2tex model")
                except Exception as e:
                    logger.warning(f"Could not load pix2tex model: {e}")
                    logger.info("Will fallback to rule-based LaTeX extraction")
                    self.model = None
        except ImportError:
            logger.warning("pix2tex not available - will use fallback method")
            self.model = None
    
    def extract_latex(self, image: np.ndarray, ocr_text: str = "") -> LaTeXResult:
        """
        Extract LaTeX from math region image.
        
        Args:
            image: Image of math region (numpy array)
            ocr_text: Original OCR text (for fallback)
            
        Returns:
            LaTeXResult object
        """
        if self.model is not None:
            try:
                return self._extract_with_pix2tex(image, ocr_text)
            except Exception as e:
                logger.warning(f"pix2tex extraction failed: {e}, using fallback")
        
        # Fallback to rule-based extraction
        return self._extract_with_rules(ocr_text)
    
    def _extract_with_pix2tex(self, image: np.ndarray, ocr_text: str) -> LaTeXResult:
        """Extract LaTeX using pix2tex model."""
        try:
            from PIL import Image as PILImage
            import torch
            
            # Convert numpy array to PIL Image
            if len(image.shape) == 2:
                pil_image = PILImage.fromarray(image, mode='L')
            else:
                pil_image = PILImage.fromarray(image)
            
            # Preprocess and run model
            self.model.eval()
            with torch.no_grad():
                prediction = self.model.predict(pil_image)
            
            confidence = 0.85  # Estimate high confidence for model output
            
            logger.info(f"Extracted LaTeX: {prediction}")
            return LaTeXResult(
                latex=prediction,
                confidence=confidence,
                original_text=ocr_text,
                model_used="pix2tex"
            )
        
        except Exception as e:
            logger.error(f"pix2tex extraction error: {e}")
            raise
    
    def _extract_with_rules(self, text: str) -> LaTeXResult:
        """
        Fallback rule-based LaTeX extraction from OCR text.
        
        This converts common mathematical notations to LaTeX.
        """
        latex = self._convert_to_latex(text)
        confidence = 0.6  # Lower confidence for rule-based
        
        logger.info(f"Rule-based LaTeX extraction: {latex}")
        return LaTeXResult(
            latex=latex,
            confidence=confidence,
            original_text=text,
            model_used="rules"
        )
    
    @staticmethod
    def _convert_to_latex(text: str) -> str:
        """Convert common notations to LaTeX."""
        latex = text
        
        # Common replacements
        replacements = {
            'sqrt(': '\\sqrt{',
            ')': '}',
            '^': '^{',
            '_': '_{',
            '∫': '\\int',
            '∑': '\\sum',
            '√': '\\sqrt',
            'π': '\\pi',
            'inf': '\\infty',
            '±': '\\pm',
            '≠': '\\neq',
            '≤': '\\leq',
            '≥': '\\geq',
            '≈': '\\approx',
            '×': '\\times',
            '÷': '\\div',
        }
        
        for old, new in replacements.items():
            latex = latex.replace(old, new)
        
        # Balance brackets if needed
        if latex.count('{') > latex.count('}'):
            latex += '}' * (latex.count('{') - latex.count('}'))
        
        return latex
    
    def extract_from_regions(
        self, 
        image: np.ndarray, 
        ocr_results: List[OCRResult]
    ) -> List[LaTeXResult]:
        """
        Extract LaTeX from all math regions in OCR results.
        
        Args:
            image: Original image
            ocr_results: List of OCR results
            
        Returns:
            List of LaTeXResult objects for math regions
        """
        latex_results = []
        
        for result in ocr_results:
            if not result.is_math_region:
                continue
            
            try:
                # Crop region from image
                bbox = result.bbox.astype(int)
                x_min = max(0, bbox[:, 0].min())
                y_min = max(0, bbox[:, 1].min())
                x_max = min(image.shape[1], bbox[:, 0].max())
                y_max = min(image.shape[0], bbox[:, 1].max())
                
                region = image[y_min:y_max, x_min:x_max]
                
                # Extract LaTeX
                latex_result = self.extract_latex(region, result.text)
                latex_results.append(latex_result)
                
            except Exception as e:
                logger.warning(f"Could not extract LaTeX from region: {e}")
                # Create fallback result
                latex_results.append(
                    self._extract_with_rules(result.text)
                )
        
        return latex_results
