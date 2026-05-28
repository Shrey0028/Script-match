"""Main pipeline for handwriting comparison."""

import numpy as np
from typing import Optional
from pathlib import Path

from .ocr.paddle_ocr import PaddleOCRExtractor
from .latex import LaTeXExtractor
from .nlp.text_normalizer import TextNormalizer
from .nlp.semantic_similarity import SemanticSimilarityCalculator
from .math.math_equivalence import MathEquivalenceChecker
from .math.token_alignment import TokenAligner
from .viz import ImageAnnotator
from .utils.logger import setup_logger
from .utils.image_utils import load_image, resize_image
from .utils.data_structures import ComparisonResult

logger = setup_logger(__name__)


class HandwritingComparatorPipeline:
    """Complete pipeline for comparing handwritten math answers."""
    
    def __init__(
        self,
        use_spacy: bool = True,
        pix2tex_model_path: Optional[str] = None,
        max_image_size: tuple = (2048, 2048)
    ):
        """
        Initialize pipeline with all components.
        
        Args:
            use_spacy: Use spaCy for NLP if available
            pix2tex_model_path: Path to pix2tex model weights
            max_image_size: Maximum image size for processing
        """
        logger.info("Initializing HandwritingComparator pipeline...")
        
        self.ocr = PaddleOCRExtractor()
        self.latex_extractor = LaTeXExtractor(model_path=pix2tex_model_path)
        self.text_normalizer = TextNormalizer(use_spacy=use_spacy)
        self.semantic_similarity = SemanticSimilarityCalculator()
        self.math_equivalence = MathEquivalenceChecker()
        self.token_aligner = TokenAligner()
        self.annotator = ImageAnnotator()
        self.max_image_size = max_image_size
        
        logger.info("Pipeline initialized successfully")
    
    def compare(
        self,
        teacher_image_path: str,
        student_image_path: str
    ) -> ComparisonResult:
        """
        Compare teacher and student handwritten answer images.
        
        Args:
            teacher_image_path: Path to teacher's image
            student_image_path: Path to student's image
            
        Returns:
            ComparisonResult object
        """
        logger.info(f"Starting comparison...")
        logger.info(f"Teacher image: {teacher_image_path}")
        logger.info(f"Student image: {student_image_path}")
        
        # Load and preprocess images
        teacher_image = load_image(teacher_image_path)
        student_image = load_image(student_image_path)
        
        teacher_image = resize_image(teacher_image, self.max_image_size)
        student_image = resize_image(student_image, self.max_image_size)
        
        # OCR
        logger.info("Running OCR on teacher image...")
        teacher_ocr = self.ocr.extract_text(teacher_image)
        
        logger.info("Running OCR on student image...")
        student_ocr = self.ocr.extract_text(student_image)
        
        # LaTeX extraction
        logger.info("Extracting LaTeX from teacher OCR results...")
        teacher_latex = self.latex_extractor.extract_from_regions(teacher_image, teacher_ocr)
        
        logger.info("Extracting LaTeX from student OCR results...")
        student_latex = self.latex_extractor.extract_from_regions(student_image, student_ocr)
        
        # Text normalization
        logger.info("Normalizing teacher text...")
        teacher_text = ' '.join([r.text for r in teacher_ocr])
        teacher_normalized = self.text_normalizer.normalize(teacher_text)
        
        logger.info("Normalizing student text...")
        student_text = ' '.join([r.text for r in student_ocr])
        student_normalized = self.text_normalizer.normalize(student_text)
        
        # Semantic similarity
        logger.info("Calculating semantic similarity...")
        semantic_sim = self.semantic_similarity.calculate_similarity(
            teacher_normalized.normalized_text,
            student_normalized.normalized_text
        )
        
        # Token alignment
        logger.info("Aligning tokens...")
        token_diffs = self.token_aligner.align_tokens(
            teacher_normalized,
            student_normalized,
            teacher_ocr,
            student_ocr
        )
        
        # Math equivalence
        math_equiv = None
        if teacher_latex and student_latex:
            try:
                logger.info("Checking math equivalence...")
                teacher_latex_str = ' '.join([l.latex for l in teacher_latex])
                student_latex_str = ' '.join([l.latex for l in student_latex])
                math_equiv = self.math_equivalence.check_equivalence(
                    teacher_latex_str,
                    student_latex_str
                )
            except Exception as e:
                logger.warning(f"Could not check math equivalence: {e}")
        
        # Create result
        result = ComparisonResult(
            teacher_ocr=teacher_ocr,
            student_ocr=student_ocr,
            teacher_latex=teacher_latex,
            student_latex=student_latex,
            teacher_normalized=[teacher_normalized],
            student_normalized=[student_normalized],
            token_diffs=token_diffs,
            semantic_similarity=semantic_sim,
            math_equivalence=math_equiv
        )
        
        logger.info("Comparison completed successfully")
        return result
    
    def annotate(
        self,
        student_image_path: str,
        token_diffs: list
    ) -> np.ndarray:
        """
        Annotate student image with token differences.
        
        Args:
            student_image_path: Path to student's image
            token_diffs: List of TokenDiff objects
            
        Returns:
            Annotated image
        """
        image = load_image(student_image_path)
        image = resize_image(image, self.max_image_size)
        annotated = self.annotator.annotate_with_diffs(image, token_diffs)
        return annotated
