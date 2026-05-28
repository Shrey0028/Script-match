"""Token alignment and diff computation."""

from typing import List, Tuple, Dict
from difflib import SequenceMatcher
import numpy as np
from ..utils.logger import setup_logger
from ..utils.data_structures import TokenDiff, TextNormalization, OCRResult

logger = setup_logger(__name__)


class TokenAligner:
    """Align and compare tokens from two texts."""
    
    def __init__(self, match_ratio: float = 0.6):
        """
        Initialize token aligner.
        
        Args:
            match_ratio: Minimum ratio for token matching (0-1)
        """
        self.match_ratio = match_ratio
    
    def align_tokens(
        self,
        teacher_norm: TextNormalization,
        student_norm: TextNormalization,
        teacher_ocr: List[OCRResult],
        student_ocr: List[OCRResult]
    ) -> List[TokenDiff]:
        """
        Align tokens and compute diffs.
        
        Args:
            teacher_norm: Normalized teacher text
            student_norm: Normalized student text
            teacher_ocr: OCR results for teacher (for bounding boxes)
            student_ocr: OCR results for student (for bounding boxes)
            
        Returns:
            List of TokenDiff objects
        """
        teacher_tokens = teacher_norm.tokens
        student_tokens = student_norm.tokens
        
        # Use SequenceMatcher for alignment
        matcher = SequenceMatcher(
            isjunk=lambda x: False,
            a=teacher_tokens,
            b=student_tokens,
            autojunk=False
        )
        
        diffs = []
        
        # Get matching blocks
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == 'equal':
                # Matching tokens
                for k in range(i2 - i1):
                    diffs.append(TokenDiff(
                        teacher_token=teacher_tokens[i1 + k],
                        student_token=student_tokens[j1 + k],
                        operation='match',
                        teacher_bbox=self._get_bbox(teacher_ocr, i1 + k),
                        student_bbox=self._get_bbox(student_ocr, j1 + k)
                    ))
            
            elif tag == 'replace':
                # Mismatched tokens
                for k in range(max(i2 - i1, j2 - j1)):
                    teacher_idx = i1 + k if k < i2 - i1 else None
                    student_idx = j1 + k if k < j2 - j1 else None
                    
                    teacher_token = teacher_tokens[teacher_idx] if teacher_idx is not None else None
                    student_token = student_tokens[student_idx] if student_idx is not None else None
                    
                    diffs.append(TokenDiff(
                        teacher_token=teacher_token,
                        student_token=student_token,
                        operation='mismatch',
                        teacher_bbox=self._get_bbox(teacher_ocr, teacher_idx) if teacher_idx is not None else None,
                        student_bbox=self._get_bbox(student_ocr, student_idx) if student_idx is not None else None
                    ))
            
            elif tag == 'insert':
                # Inserted tokens in student
                for k in range(j2 - j1):
                    diffs.append(TokenDiff(
                        teacher_token=None,
                        student_token=student_tokens[j1 + k],
                        operation='insertion',
                        teacher_bbox=None,
                        student_bbox=self._get_bbox(student_ocr, j1 + k)
                    ))
            
            elif tag == 'delete':
                # Deleted tokens from teacher
                for k in range(i2 - i1):
                    diffs.append(TokenDiff(
                        teacher_token=teacher_tokens[i1 + k],
                        student_token=None,
                        operation='deletion',
                        teacher_bbox=self._get_bbox(teacher_ocr, i1 + k),
                        student_bbox=None
                    ))
        
        logger.info(f"Aligned {len(diffs)} token differences")
        return diffs
    
    @staticmethod
    def _get_bbox(ocr_results: List[OCRResult], token_index: int) -> np.ndarray:
        """Get bounding box for a token index."""
        if token_index is None or token_index >= len(ocr_results):
            return None
        
        return ocr_results[token_index].bbox
    
    def get_diff_statistics(self, diffs: List[TokenDiff]) -> Dict[str, int]:
        """Get statistics about token diffs."""
        stats = {
            'total': len(diffs),
            'matches': sum(1 for d in diffs if d.operation == 'match'),
            'mismatches': sum(1 for d in diffs if d.operation == 'mismatch'),
            'insertions': sum(1 for d in diffs if d.operation == 'insertion'),
            'deletions': sum(1 for d in diffs if d.operation == 'deletion'),
        }
        
        if stats['total'] > 0:
            stats['match_rate'] = stats['matches'] / stats['total']
        else:
            stats['match_rate'] = 0.0
        
        return stats
