"""Unit tests for visualization module."""

import pytest
import numpy as np
from src.viz import ImageAnnotator
from src.utils.data_structures import TokenDiff


class TestImageAnnotator:
    """Test image annotation."""
    
    @pytest.fixture
    def sample_image(self):
        """Create a sample image."""
        return np.ones((100, 100, 3), dtype=np.uint8) * 255
    
    @pytest.fixture
    def sample_diffs(self):
        """Create sample token diffs."""
        bbox = np.array([[10, 10], [30, 10], [30, 30], [10, 30]])
        return [
            TokenDiff("a", "a", "match", bbox, bbox),
            TokenDiff("b", "c", "mismatch", bbox, bbox),
        ]
    
    def test_annotate_with_diffs(self, sample_image, sample_diffs):
        """Test image annotation with diffs."""
        annotated = ImageAnnotator.annotate_with_diffs(sample_image, sample_diffs)
        
        assert annotated.shape == sample_image.shape
        assert not np.array_equal(annotated, sample_image)  # Should be different
    
    def test_side_by_side(self, sample_image):
        """Test side-by-side comparison creation."""
        composite = ImageAnnotator.create_side_by_side(sample_image, sample_image)
        
        assert composite.shape[0] == sample_image.shape[0]
        assert composite.shape[1] == sample_image.shape[1] * 2
    
    def test_draw_legend(self, sample_image):
        """Test legend drawing."""
        with_legend = ImageAnnotator.draw_legend(sample_image)
        
        assert with_legend is not None
        assert len(with_legend.shape) == 3  # Is an image (height, width, channels)
        assert with_legend.shape[0] >= sample_image.shape[0]  # Height should be same or larger
