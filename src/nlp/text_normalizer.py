"""Text normalization and processing."""

import re
from typing import List, Tuple
from ..utils.logger import setup_logger
from ..utils.data_structures import TextNormalization

logger = setup_logger(__name__)

try:
    import spacy
    SPACY_AVAILABLE = True
except ImportError:
    SPACY_AVAILABLE = False
    logger.warning("spaCy not available")

try:
    from nltk.tokenize import word_tokenize
    from nltk.stem import WordNetLemmatizer
    import nltk
    try:
        nltk.data.find('tokenizers/punkt')
    except LookupError:
        nltk.download('punkt', quiet=True)
    try:
        nltk.data.find('corpora/wordnet')
    except LookupError:
        nltk.download('wordnet', quiet=True)
    NLTK_AVAILABLE = True
except ImportError:
    NLTK_AVAILABLE = False
    logger.warning("NLTK not available")


class TextNormalizer:
    """Normalize and process text."""
    
    def __init__(self, use_spacy: bool = True):
        """
        Initialize text normalizer.
        
        Args:
            use_spacy: Use spaCy if available, otherwise use NLTK
        """
        self.use_spacy = use_spacy and SPACY_AVAILABLE
        self.nlp = None
        self.lemmatizer = None
        
        if self.use_spacy:
            try:
                self.nlp = spacy.load("en_core_web_sm")
                logger.info("Loaded spaCy model")
            except OSError:
                logger.warning("spaCy model not found, using NLTK")
                self.use_spacy = False
                if NLTK_AVAILABLE:
                    self.lemmatizer = WordNetLemmatizer()
        elif NLTK_AVAILABLE:
            self.lemmatizer = WordNetLemmatizer()
    
    def normalize(self, text: str) -> TextNormalization:
        """
        Normalize text: tokenize, lemmatize, fix grammar.
        
        Args:
            text: Input text
            
        Returns:
            TextNormalization object
        """
        # Clean text
        normalized = self._clean_text(text)
        
        # Tokenize
        tokens = self._tokenize(normalized)
        
        # Lemmatize
        lemmas = self._lemmatize(tokens)
        
        return TextNormalization(
            original_text=text,
            normalized_text=normalized,
            tokens=tokens,
            lemmas=lemmas
        )
    
    def _clean_text(self, text: str) -> str:
        """Clean and preprocess text."""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Fix common OCR errors
        text = self._fix_ocr_errors(text)
        
        # Remove special characters except math symbols
        math_chars = set('+-*/<>=√∫∑πxyzαβγθ()[]{}^_%.,;:!?')
        cleaned = ''.join(c for c in text if c.isalnum() or c in math_chars or c.isspace())
        
        return cleaned
    
    @staticmethod
    def _fix_ocr_errors(text: str) -> str:
        """
        Fix common OCR character misrecognitions contextually.
        E.g., converting 'l' to '1' in numbers or '0' to 'o' in words.
        """
        if not text:
            return text
            
        # 1. Correct 'l', 'I', or '|' to '1' when adjacent to digits
        # Matches 'l00' -> '100', '10l' -> '101', etc.
        text = re.sub(r'(?<=\d)[lI|](?=\d)|(?<=\d)[lI|]|[lI|](?=\d)', '1', text)
        
        # 2. Correct capital 'O' to digit '0' when adjacent to digits
        # Matches '1O0' -> '100', '5O' -> '50'
        text = re.sub(r'(?<=\d)O(?=\d)|(?<=\d)O|O(?=\d)', '0', text)
        
        # 3. Correct digit '0' to lowercase 'o' when adjacent to letters
        # Matches 's0lve' -> 'solve', 't0' -> 'to'
        text = re.sub(r'(?<=[a-zA-Z])0(?=[a-zA-Z])|(?<=[a-zA-Z])0|0(?=[a-zA-Z])', 'o', text)
        
        # 4. Standard character substitutions
        fixes = {
            'rn': 'm',  # 'rn' looks like 'm'
            '|': 'l',   # Pipe to letter l when not in a number
        }
        
        # Apply standard vocabulary replacements
        for err, fix in fixes.items():
            text = text.replace(err, fix)
            
        return text
    
    def _tokenize(self, text: str) -> List[str]:
        """Tokenize text."""
        if self.use_spacy and self.nlp:
            doc = self.nlp(text)
            tokens = [token.text for token in doc]
        elif NLTK_AVAILABLE:
            tokens = word_tokenize(text)
        else:
            # Fallback: simple split
            tokens = text.split()
        
        return tokens
    
    def _lemmatize(self, tokens: List[str]) -> List[str]:
        """Lemmatize tokens."""
        if self.use_spacy and self.nlp:
            doc = self.nlp(' '.join(tokens))
            lemmas = [token.lemma_ for token in doc]
        elif self.lemmatizer:
            lemmas = [self.lemmatizer.lemmatize(token) for token in tokens]
        else:
            lemmas = tokens  # No lemmatization available
        
        return lemmas
