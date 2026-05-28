"""Data structures for pipeline."""

from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any, Optional, Tuple
import numpy as np
from datetime import datetime

@dataclass
class OCRResult:
    """Result from OCR processing."""
    text: str
    confidence: float
    bbox: np.ndarray  # [N, 4, 2] array of corner coordinates
    bbox_index: int = 0  # Index in original list
    is_math_region: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'text': self.text,
            'confidence': self.confidence,
            'bbox': self.bbox.tolist() if isinstance(self.bbox, np.ndarray) else self.bbox,
            'bbox_index': self.bbox_index,
            'is_math_region': self.is_math_region
        }

@dataclass
class LaTeXResult:
    """Result from LaTeX extraction."""
    latex: str
    confidence: float
    original_text: str
    model_used: str = "pix2tex"
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

@dataclass
class TextNormalization:
    """Result from text normalization."""
    original_text: str
    normalized_text: str
    tokens: List[str]
    lemmas: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

@dataclass
class TokenDiff:
    """Result from token alignment."""
    teacher_token: Optional[str]
    student_token: Optional[str]
    operation: str  # 'match', 'mismatch', 'insertion', 'deletion'
    teacher_bbox: Optional[np.ndarray] = None
    student_bbox: Optional[np.ndarray] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'teacher_token': self.teacher_token,
            'student_token': self.student_token,
            'operation': self.operation,
            'teacher_bbox': self.teacher_bbox.tolist() if isinstance(self.teacher_bbox, np.ndarray) else None,
            'student_bbox': self.student_bbox.tolist() if isinstance(self.student_bbox, np.ndarray) else None,
        }

@dataclass
class MathEquivalenceResult:
    """Result from math equivalence checking."""
    is_equivalent: bool
    teacher_expr: str
    student_expr: str
    error: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

@dataclass
class ComparisonResult:
    """Complete comparison result."""
    teacher_ocr: List[OCRResult]
    student_ocr: List[OCRResult]
    teacher_latex: List[LaTeXResult]
    student_latex: List[LaTeXResult]
    teacher_normalized: List[TextNormalization]
    student_normalized: List[TextNormalization]
    token_diffs: List[TokenDiff]
    semantic_similarity: float
    math_equivalence: Optional[MathEquivalenceResult] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'teacher_ocr': [x.to_dict() for x in self.teacher_ocr],
            'student_ocr': [x.to_dict() for x in self.student_ocr],
            'teacher_latex': [x.to_dict() for x in self.teacher_latex],
            'student_latex': [x.to_dict() for x in self.student_latex],
            'teacher_normalized': [x.to_dict() for x in self.teacher_normalized],
            'student_normalized': [x.to_dict() for x in self.student_normalized],
            'token_diffs': [x.to_dict() for x in self.token_diffs],
            'semantic_similarity': self.semantic_similarity,
            'math_equivalence': self.math_equivalence.to_dict() if self.math_equivalence else None,
            'timestamp': self.timestamp,
        }
