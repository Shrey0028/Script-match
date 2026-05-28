"""Unit tests for NLP module."""

import pytest
from src.nlp.text_normalizer import TextNormalizer
from src.nlp.semantic_similarity import SemanticSimilarityCalculator


class TestTextNormalizer:
    """Test text normalization."""
    
    @pytest.fixture
    def normalizer(self):
        """Create text normalizer."""
        return TextNormalizer(use_spacy=False)  # Use NLTK for testing
    
    def test_normalize_text(self, normalizer):
        """Test text normalization."""
        result = normalizer.normalize("Hello World")
        
        assert result.original_text == "Hello World"
        assert result.normalized_text == "Hello World"
        assert len(result.tokens) > 0
        assert len(result.lemmas) > 0
    
    def test_clean_text(self, normalizer):
        """Test text cleaning."""
        # Test whitespace normalization
        cleaned = normalizer._clean_text("Hello   World   ")
        assert "   " not in cleaned
        assert cleaned.strip() == cleaned
    
    def test_tokenization(self, normalizer):
        """Test tokenization."""
        tokens = normalizer._tokenize("Hello world test")
        assert len(tokens) >= 2
        assert any("hello" in t.lower() for t in tokens)


class TestSemanticSimilarity:
    """Test semantic similarity calculator."""
    
    @pytest.fixture
    def similarity_calculator(self):
        """Create semantic similarity calculator."""
        return SemanticSimilarityCalculator()
    
    def test_similarity_same_text(self, similarity_calculator):
        """Test similarity of identical texts."""
        if similarity_calculator.model is None:
            pytest.skip("Model not available")
        
        sim = similarity_calculator.calculate_similarity("test", "test")
        assert sim > 0.9  # Should be very similar
    
    def test_similarity_different_text(self, similarity_calculator):
        """Test similarity of different texts."""
        if similarity_calculator.model is None:
            pytest.skip("Model not available")
        
        sim = similarity_calculator.calculate_similarity("cat", "dog")
        assert 0 <= sim <= 1
    
    def test_batch_similarity(self, similarity_calculator):
        """Test batch similarity calculation."""
        if similarity_calculator.model is None:
            pytest.skip("Model not available")
        
        texts1 = ["test", "hello"]
        texts2 = ["test", "world"]
        
        sims = similarity_calculator.calculate_batch_similarity(texts1, texts2)
        assert len(sims) == 2
        assert all(0 <= s <= 1 for s in sims)
