"""Constants and configurations for handwriting comparator."""

# Color codes for visualization
COLOR_MATCH = (0, 255, 0)  # Green
COLOR_MISMATCH = (0, 0, 255)  # Red
COLOR_INSERTION = (255, 165, 0)  # Orange
COLOR_DELETION = (255, 0, 255)  # Magenta
COLOR_MATH_REGION = (0, 255, 255)  # Cyan

# Model configurations
PADDLE_OCR_LANG = ['en', 'ch']  # English + Chinese support
PADDLE_OCR_USE_ANGLE_CLS = True

# Confidence thresholds
OCR_CONFIDENCE_THRESHOLD = 0.5
SEMANTIC_SIMILARITY_THRESHOLD = 0.7

# Image processing
MAX_IMAGE_SIZE = (2048, 2048)
DPI = 150

# Text processing
TOKENIZATION_METHOD = 'spacy'  # or 'nltk'
LEMMATIZATION_ENABLED = True

# Math processing
MATH_EQUIVALENCE_TIMEOUT = 5  # seconds
SYMPY_SIMPLIFY_SECONDS = 3

# Model paths (relative to project root)
PIX2TEX_MODEL_PATH = "models/pix2tex_weights.pth"
SENTENCE_TRANSFORMER_MODEL = "all-MiniLM-L6-v2"

# Visualization
ANNOTATION_LINE_WIDTH = 2
ANNOTATION_FONT_SIZE = 0.6
ANNOTATION_FONT_THICKNESS = 1
