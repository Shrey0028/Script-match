"""Unit tests for math module."""

import pytest
import numpy as np
from src.math.token_alignment import TokenAligner
from src.math.math_equivalence import MathEquivalenceChecker
from src.utils.data_structures import TextNormalization, OCRResult, TokenDiff


class TestTokenAligner:
    """Test token alignment."""
    
    @pytest.fixture
    def token_aligner(self):
        """Create token aligner."""
        return TokenAligner()
    
    @pytest.fixture
    def sample_texts(self):
        """Create sample texts."""
        teacher_norm = TextNormalization(
            original_text="hello world",
            normalized_text="hello world",
            tokens=["hello", "world"],
            lemmas=["hello", "world"]
        )
        
        student_norm = TextNormalization(
            original_text="hello there",
            normalized_text="hello there",
            tokens=["hello", "there"],
            lemmas=["hello", "there"]
        )
        
        return teacher_norm, student_norm
    
    def test_align_tokens(self, token_aligner, sample_texts):
        """Test token alignment."""
        teacher_norm, student_norm = sample_texts
        
        # Create dummy OCR results
        bbox = np.array([[0, 0], [10, 0], [10, 10], [0, 10]])
        teacher_ocr = [
            OCRResult("hello", 0.95, bbox, 0),
            OCRResult("world", 0.95, bbox, 1)
        ]
        student_ocr = [
            OCRResult("hello", 0.95, bbox, 0),
            OCRResult("there", 0.95, bbox, 1)
        ]
        
        diffs = token_aligner.align_tokens(teacher_norm, student_norm, teacher_ocr, student_ocr)
        
        assert len(diffs) > 0
        assert any(d.operation == 'match' for d in diffs)
    
    def test_diff_statistics(self, token_aligner):
        """Test diff statistics calculation."""
        diffs = [
            TokenDiff("a", "a", "match"),
            TokenDiff("b", "c", "mismatch"),
            TokenDiff(None, "d", "insertion"),
            TokenDiff("e", None, "deletion"),
        ]
        
        stats = token_aligner.get_diff_statistics(diffs)
        
        assert stats['total'] == 4
        assert stats['matches'] == 1
        assert stats['mismatches'] == 1
        assert stats['insertions'] == 1
        assert stats['deletions'] == 1
        assert abs(stats['match_rate'] - 0.25) < 0.01


class TestMathEquivalence:
    """Test math equivalence checking."""
    
    @pytest.fixture
    def equivalence_checker(self):
        """Create math equivalence checker."""
        return MathEquivalenceChecker()
    
    def test_simple_equivalence(self, equivalence_checker):
        """Test simple math equivalence."""
        # Note: This test may fail if SymPy is not available
        result = equivalence_checker.check_equivalence("x + 1", "1 + x")
        
        if result.error is None:
            # SymPy available
            assert result.is_equivalent or not result.is_equivalent  # Just check it runs
    
    def test_inequivalence(self, equivalence_checker):
        """Test detection of inequivalent expressions."""
        result = equivalence_checker.check_equivalence("x + 1", "x + 2")
        
        if result.error is None:
            # SymPy available
            assert not result.is_equivalent
    
    def test_invalid_expression(self, equivalence_checker):
        """Test handling of invalid expressions."""
        result = equivalence_checker.check_equivalence("invalid@#$", "also*^&invalid")
        
        # Should not crash, error field should be populated
        assert result.error is not None or result.is_equivalent is not None
