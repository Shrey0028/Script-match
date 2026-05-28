# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Option 1: Docker (Fastest)

```bash
# Build the image
docker build -t handwriting-comparator .

# Run the container
docker run -p 8501:8501 handwriting-comparator

# Open browser to http://localhost:8501
```

### Option 2: Local Installation

```bash
# 1. Clone and enter directory
cd /path/to/handwriting-comparator

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # or: venv\Scripts\activate on Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Install system packages
# macOS:
brew install tesseract

# Ubuntu/Debian:
sudo apt-get install tesseract-ocr

# 5. Download models
python -m spacy download en_core_web_sm

# 6. Run application
streamlit run app/streamlit_app.py
```

### Option 3: Generate Synthetic Data & Test

```bash
# Generate sample images
python scripts/gen_synthetic_samples.py

# Run tests
pytest src/tests/ -v

# Open Jupyter notebook demo
jupyter notebook notebooks/eval_demo.ipynb
```

---

## 📋 Project Structure

```
handwriting-comparator/
├── app/
│   └── streamlit_app.py           # Main UI
├── src/
│   ├── pipeline.py                # Main orchestrator
│   ├── ocr/                       # Text extraction
│   ├── latex/                     # Math expression parsing
│   ├── nlp/                       # Text processing
│   ├── math/                      # Symbolic computation
│   ├── viz/                       # Annotation & visualization
│   ├── utils/                     # Shared utilities
│   └── tests/                     # Unit tests
├── notebooks/
│   └── eval_demo.ipynb            # Demo notebook
├── scripts/
│   └── gen_synthetic_samples.py   # Sample generator
├── data/
│   └── sample_inputs/             # Sample images
├── Dockerfile                      # Container config
├── requirements.txt                # Dependencies
├── README.md                       # Full documentation
├── ARCHITECTURE.md                # System design
└── EVALUATION_REPORT.md           # Performance analysis
```

---

## 🎯 Usage

### Via Web UI

1. Open http://localhost:8501
2. Upload teacher's image
3. Upload student's image
4. Click "Compare Answers"
5. View metrics, diffs, and annotation
6. Download JSON report or annotated image

### Via Python API

```python
from src.pipeline import HandwritingComparatorPipeline
import json

# Create pipeline
pipeline = HandwritingComparatorPipeline()

# Compare images
result = pipeline.compare("teacher.png", "student.png")

# Access results
print(f"Similarity: {result.semantic_similarity:.1%}")
print(f"Token Matches: {len([d for d in result.token_diffs if d.operation == 'match'])}")
print(f"Math Equivalent: {result.math_equivalence.is_equivalent if result.math_equivalence else 'N/A'}")

# Save report
with open("report.json", "w") as f:
    json.dump(result.to_dict(), f, indent=2, default=str)

# Annotate image
annotated = pipeline.annotate("student.png", result.token_diffs)
from src.utils.image_utils import save_image
save_image(annotated, "annotated.png")
```

---

## 🧪 Testing

```bash
# Run all tests
pytest

# Run specific test file
pytest src/tests/test_ocr.py -v

# Run with coverage
pytest --cov=src --cov-report=html

# Run integration tests
pytest src/tests/test_integration.py -v
```

---

## ⚙️ Configuration

Edit `src/utils/constants.py` to customize:

```python
# OCR settings
OCR_CONFIDENCE_THRESHOLD = 0.5
PADDLE_OCR_LANG = ['en', 'ch']

# Model settings
SENTENCE_TRANSFORMER_MODEL = "all-MiniLM-L6-v2"
MATH_EQUIVALENCE_TIMEOUT = 5

# Image settings
MAX_IMAGE_SIZE = (2048, 2048)

# Visualization
COLOR_MATCH = (0, 255, 0)        # Green
COLOR_MISMATCH = (0, 0, 255)     # Red
COLOR_INSERTION = (255, 165, 0)  # Orange
COLOR_DELETION = (255, 0, 255)   # Magenta
```

---

## 📊 Pipeline Flow

```
Image Upload
    ↓
OCR (PaddleOCR/Tesseract)
    ↓
LaTeX Extraction (pix2tex/rules)
    ↓
Text Normalization (spaCy/NLTK)
    ↓
Token Alignment (SequenceMatcher)
    ↓
Semantic Similarity (SentenceTransformer)
    ↓
Math Equivalence (SymPy)
    ↓
Visualization (OpenCV)
    ↓
Results JSON + Annotated Image
```

---

## 🔧 Troubleshooting

### "PaddleOCR not found"
```bash
pip install paddleocr
```

### "Tesseract not installed"
- macOS: `brew install tesseract`
- Ubuntu: `sudo apt-get install tesseract-ocr`
- Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki

### "spaCy model not found"
```bash
python -m spacy download en_core_web_sm
```

### "SentenceTransformer model download fails"
```python
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('all-MiniLM-L6-v2')
# This downloads the model to ~/.cache/huggingface/
```

### Memory issues
```python
# Reduce image size
pipeline = HandwritingComparatorPipeline(max_image_size=(1024, 1024))
```

### Slow processing
- Increase timeout for math checking: Edit `MATH_EQUIVALENCE_TIMEOUT` in constants.py
- Reduce image size (see above)
- Use smaller OCR confidence threshold to skip low-confidence results

---

## 📚 Documentation

- **Full README**: See README.md
- **Architecture**: See ARCHITECTURE.md  
- **Evaluation**: See EVALUATION_REPORT.md
- **API Docs**: Docstrings in source code
- **Demo**: notebooks/eval_demo.ipynb

---

## 🐳 Docker Tips

```bash
# Build with tag
docker build -t handwriting-comparator:v1.0 .

# Run with volume mount
docker run -p 8501:8501 -v $(pwd)/data:/app/data handwriting-comparator

# Run with environment variables
docker run -p 8501:8501 -e PYTHONUNBUFFERED=1 handwriting-comparator

# View logs
docker logs <container_id>

# Enter container shell
docker exec -it <container_id> bash
```

---

## ✅ Verification Checklist

- [ ] Images load correctly
- [ ] OCR extracts text (with confidence)
- [ ] LaTeX expressions parse
- [ ] Tokens align properly
- [ ] Semantic similarity computes (0-1 range)
- [ ] Math equivalence checks
- [ ] Visualization annotates image
- [ ] JSON report downloads
- [ ] Tests pass (`pytest`)
- [ ] Docker builds successfully

---

## 🚨 Known Limitations

- Cursive handwriting: ~40-50% accuracy (vs ~85% for print)
- Complex multi-line equations: Partial support
- Processing time: 3-10 seconds on CPU
- Requires clear, well-lit images for best results

See EVALUATION_REPORT.md for detailed limitations and improvements.

---

## 📞 Support

1. Check README.md (Full documentation)
2. Review notebooks/eval_demo.ipynb (Working examples)
3. Look at src/tests/ (Test cases with usage)
4. Check docstrings in source code (API documentation)

---

**Ready to go!** 🎉 Start with: `streamlit run app/streamlit_app.py`
