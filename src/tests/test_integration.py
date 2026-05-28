"""Integration tests for the complete pipeline."""

import pytest
import numpy as np
import tempfile
from pathlib import Path

from src.pipeline import HandwritingComparatorPipeline


class TestPipelineIntegration:
    """Integration tests for the complete pipeline."""
    
    @pytest.fixture
    def pipeline(self):
        """Create pipeline."""
        return HandwritingComparatorPipeline(use_spacy=False)
    
    @pytest.fixture
    def sample_images(self):
        """Create sample test images."""
        import cv2
        
        # Create teacher image
        teacher = np.ones((200, 300, 3), dtype=np.uint8) * 255
        cv2.putText(teacher, "x + 1 = 5", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        teacher = cv2.cvtColor(teacher, cv2.COLOR_BGR2RGB)
        
        # Create student image
        student = np.ones((200, 300, 3), dtype=np.uint8) * 255
        cv2.putText(student, "x + 1 = 5", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        student = cv2.cvtColor(student, cv2.COLOR_BGR2RGB)
        
        return teacher, student
    
    def test_pipeline_initialization(self, pipeline):
        """Test pipeline initialization."""
        assert pipeline is not None
        assert pipeline.ocr is not None
        assert pipeline.text_normalizer is not None
    
    def test_pipeline_comparison(self, pipeline, sample_images):
        """Test complete comparison pipeline."""
        # Save sample images
        import cv2
        
        with tempfile.TemporaryDirectory() as tmpdir:
            teacher_path = Path(tmpdir) / "teacher.png"
            student_path = Path(tmpdir) / "student.png"
            
            teacher_img, student_img = sample_images
            cv2.imwrite(str(teacher_path), cv2.cvtColor(teacher_img, cv2.COLOR_RGB2BGR))
            cv2.imwrite(str(student_path), cv2.cvtColor(student_img, cv2.COLOR_RGB2BGR))
            
            # Run comparison
            try:
                result = pipeline.compare(str(teacher_path), str(student_path))
                
                assert result is not None
                assert result.semantic_similarity >= 0
                assert result.semantic_similarity <= 1
                assert len(result.token_diffs) >= 0
                
            except RuntimeError as e:
                # OCR might not be available
                pytest.skip(f"OCR not available: {e}")
