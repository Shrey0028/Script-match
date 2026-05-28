# Architecture Diagram

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         STREAMLIT WEB APPLICATION                           │
│                                                                             │
│  ┌─────────────────────┐            ┌──────────────────────────────────┐  │
│  │   Input Interface   │            │     Results Display              │  │
│  ├─────────────────────┤            ├──────────────────────────────────┤  │
│  │ • File Upload       │            │ • Metrics Panel                  │  │
│  │ • Parameter Config  │            │ • Token Diff Table               │  │
│  │ • Image Preview     │            │ • Annotated Image                │  │
│  └────────────┬────────┘            │ • Side-by-side Comparison        │  │
│               │                     │ • Download JSON & Image          │  │
│               └─────────────────────┤────────────────────────────────┬─┘  │
│                                     │                                │    │
└─────────────────────────────────────┼────────────────────────────────┼────┘
                                      │                                │
                                      ▼                                ▲
┌─────────────────────────────────────────────────────────────────────┴────┐
│                    MAIN PIPELINE ORCHESTRATOR                            │
│            (src/pipeline.py: HandwritingComparatorPipeline)              │
└─────────────────────────────────────────────────────────────────────┬────┘
                                                                      │
                ┌─────────────────────────────────────────────────────┘
                │
       ┌────────┴────────┬────────────┬─────────────┬──────────────┐
       ▼                 ▼            ▼             ▼              ▼
   ┌────────┐      ┌──────────┐  ┌──────────┐ ┌──────────┐  ┌─────────┐
   │  OCR   │      │ LaTeX    │  │  NLP     │ │  Math    │  │   Viz   │
   │ Module │      │ Extractor│  │ Normalizer│ │Equivalence│ │Annotator│
   └────────┘      └──────────┘  └──────────┘ └──────────┘  └─────────┘
       │                │            │             │             │
       │                │            │             │             │
   ┌───┴────────────────┴────────────┴─────────────┴─────────────┴──┐
   │           COMPONENT MODULES (src/)                            │
   ├─────────────────────────────────────────────────────────────────┤
   │                                                                 │
   │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐ │
   │  │    OCR       │  │    LaTeX     │  │   Token Alignment    │ │
   │  ├──────────────┤  ├──────────────┤  ├──────────────────────┤ │
   │  │PaddleOCR +  │  │pix2tex +     │  │SequenceMatcher for  │ │
   │  │Tesseract    │  │rule-based    │  │token-level diffs     │ │
   │  │fallback     │  │fallback      │  │(match/mismatch/ins/  │ │
   │  │             │  │              │  │ del) with bbox maps  │ │
   │  └──────────────┘  └──────────────┘  └──────────────────────┘ │
   │                                                                 │
   │  ┌──────────────────────┐  ┌──────────────────────────────┐   │
   │  │ Text Normalization   │  │ Semantic Similarity          │   │
   │  ├──────────────────────┤  ├──────────────────────────────┤   │
   │  │Tokenization (spaCy/  │  │SentenceTransformer           │   │
   │  │NLTK)                 │  │(all-MiniLM-L6-v2)            │   │
   │  │Lemmatization         │  │Cosine similarity             │   │
   │  │Grammar fixes         │  │0.0-1.0 range                │   │
   │  └──────────────────────┘  └──────────────────────────────┘   │
   │                                                                 │
   │  ┌──────────────────────┐  ┌──────────────────────────────┐   │
   │  │ Math Equivalence     │  │ Image Annotation             │   │
   │  ├──────────────────────┤  ├──────────────────────────────┤   │
   │  │SymPy symbolic       │  │Color-coded bounding boxes    │   │
   │  │computation           │  │Green: match                  │   │
   │  │Multiple parsing      │  │Red: mismatch                 │   │
   │  │strategies            │  │Orange: insertion             │   │
   │  │5-sec timeout         │  │Magenta: deletion             │   │
   │  └──────────────────────┘  └──────────────────────────────┘   │
   │                                                                 │
   └─────────────────────────────────────────────────────────────────┘
       │                │            │             │             │
       │                │            │             │             │
       ▼                ▼            ▼             ▼              ▼
   ┌────────────────────────────────────────────────────────────────┐
   │              DATA STRUCTURES & UTILITIES                       │
   ├────────────────────────────────────────────────────────────────┤
   │                                                                │
   │ • OCRResult           • TokenDiff                             │
   │ • LaTeXResult         • ComparisonResult                      │
   │ • TextNormalization   • MathEquivalenceResult                 │
   │ • ImageUtils          • Constants & Logger                    │
   │                                                                │
   └────────────────────────────────────────────────────────────────┘


## Data Flow

┌─────────────────────┐
│  Teacher Image      │
│  Student Image      │
└────────┬────────────┘
         │
         ▼
    ┌─────────────────────────────────┐
    │   Image Preprocessing           │
    │ (Load, Resize, Validate)       │
    └────────┬────────────────────────┘
             │
    ┌────────┴────────┐
    │                 │
    ▼                 ▼
┌─────────────────┐ ┌─────────────────┐
│ Teacher OCR     │ │ Student OCR     │
│ (Text + Boxes)  │ │ (Text + Boxes)  │
└────────┬────────┘ └────────┬────────┘
         │                   │
    ┌────┴────┬──────────┬───┴────┐
    │          │          │         │
    ▼          ▼          ▼         ▼
┌──────┐ ┌─────────┐ ┌──────┐ ┌─────────┐
│Text  │ │Bbox &   │ │Math  │ │LaTeX    │
│      │ │Conf     │ │Region│ │Extract  │
└──────┘ └─────────┘ └──────┘ └─────────┘
    │          │
    ▼          ▼
┌─────────────────────────────────────┐
│ Text Normalization                  │
│ (Tokenize, Lemmatize)              │
└────────┬────────────────────────────┘
         │
    ┌────┴────────┐
    │             │
    ▼             ▼
┌──────────────┐ ┌───────────────────┐
│Semantic      │ │Token Alignment    │
│Similarity    │ │(Diffs + Bboxes)   │
└──────┬───────┘ └─────────┬─────────┘
       │                   │
       ▼                   ▼
    ┌─────────────────────────────────┐
    │ Math Equivalence Check          │
    │ (Optional, if LaTeX available)  │
    └────────┬────────────────────────┘
             │
    ┌────────┴─────────────────┐
    │                          │
    ▼                          ▼
┌─────────────────┐    ┌──────────────────┐
│Annotate Image   │    │Generate Report   │
│(Color Boxes)    │    │(JSON Summary)    │
└────────┬────────┘    └────────┬─────────┘
         │                      │
         └──────────┬───────────┘
                    │
                    ▼
            ┌──────────────────┐
            │ Display Results  │
            │ (UI Tabs)        │
            └──────────────────┘


## Module Dependencies

```
streamlit_app.py
    │
    ├── pipeline.py (HandwritingComparatorPipeline)
    │   ├── ocr/paddle_ocr.py (PaddleOCRExtractor)
    │   │   └── utils/data_structures.py (OCRResult)
    │   ├── latex/ (LaTeXExtractor)
    │   │   └── utils/data_structures.py (LaTeXResult)
    │   ├── nlp/text_normalizer.py (TextNormalizer)
    │   │   └── utils/data_structures.py (TextNormalization)
    │   ├── nlp/semantic_similarity.py (SemanticSimilarityCalculator)
    │   ├── math/math_equivalence.py (MathEquivalenceChecker)
    │   │   └── utils/data_structures.py (MathEquivalenceResult)
    │   ├── math/token_alignment.py (TokenAligner)
    │   │   └── utils/data_structures.py (TokenDiff)
    │   ├── viz/ (ImageAnnotator)
    │   └── utils/
    │       ├── image_utils.py
    │       ├── constants.py
    │       ├── logger.py
    │       └── data_structures.py (ComparisonResult)
    │
    └── External Libraries
        ├── paddleocr (OCR engine)
        ├── pytesseract (OCR fallback)
        ├── spacy (NLP)
        ├── nltk (NLP fallback)
        ├── sentence_transformers (Embeddings)
        ├── sympy (Math symbolic)
        ├── opencv-python (Image processing)
        └── numpy, scipy (Numerical)
```

## Processing Pipeline Steps

```
1. INPUT VALIDATION
   ├── Load images
   ├── Validate format
   ├── Resize to max_size
   └── Check image quality

2. OPTICAL CHARACTER RECOGNITION (OCR)
   ├── PaddleOCR extraction
   │   ├── Extract text
   │   ├── Get bounding boxes
   │   ├── Compute confidence
   │   └── Detect math regions
   ├── Fallback to Tesseract if needed
   └── Output: [OCRResult]

3. LaTeX EXTRACTION (for math regions)
   ├── pix2tex model (if available)
   │   ├── Crop math regions
   │   ├── Infer LaTeX
   │   └── Confidence estimation
   ├── Fallback to rules
   │   └── Regex/heuristic conversion
   └── Output: [LaTeXResult]

4. TEXT NORMALIZATION
   ├── Clean text (whitespace, special chars)
   ├── Tokenization (spaCy/NLTK)
   ├── Lemmatization
   ├── Grammar fixing (optional)
   └── Output: [TextNormalization]

5. SEMANTIC SIMILARITY
   ├── Encode normalized texts
   │   └── SentenceTransformer embeddings
   ├── Compute cosine similarity
   └── Output: float [0-1]

6. TOKEN ALIGNMENT & DIFF
   ├── SequenceMatcher alignment
   ├── Classify operations (match/mismatch/ins/del)
   ├── Map tokens to bboxes
   └── Output: [TokenDiff]

7. MATH EQUIVALENCE (optional)
   ├── Parse LaTeX to SymPy
   ├── Attempt simplification
   ├── Check if difference == 0
   ├── Timeout protection
   └── Output: MathEquivalenceResult

8. VISUALIZATION
   ├── Annotate student image
   │   ├── Draw colored bboxes
   │   ├── Add token labels
   │   └── Add legend
   ├── Create side-by-side
   └── Output: Annotated Image

9. REPORT GENERATION
   ├── Compile all metrics
   ├── Serialize to JSON
   ├── Package images
   └── Output: ComparisonResult
```

## CPU vs GPU Considerations

All components are optimized for CPU:
- **PaddleOCR**: `use_gpu=False` explicitly set
- **SentenceTransformer**: Auto-selects CPU if no GPU
- **SymPy**: Pure Python (CPU only)
- **OpenCV**: CPU optimized

GPU support could be added:
```python
# In future versions:
# paddle_ocr = PaddleOCR(use_gpu=True)  # CUDA
# model = SentenceTransformer('all-MiniLM-L6-v2', device='cuda')
```

---

**Legend:**
- Rounded boxes: Classes/Objects
- Rectangles: Functions/Processes
- Diamonds: Decision points
- Arrows: Data flow direction
