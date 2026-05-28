# 📝 Handwriting Comparator

[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue.svg?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)
[![Build Status](https://img.shields.io/badge/tests-19%20passed-emerald?style=for-the-badge)](https://github.com/)

An advanced **Computer Vision, OCR, and Natural Language Processing (NLP)** pipeline built to compare handwritten mathematical answer sheets. The system extracts text/formulas, normalizes terms, aligns tokens, and verifies symbolic mathematical equivalence using an algebraic kernel.

Featuring **two high-fidelity user interfaces**: a stunning, modern **SaaS Single-Page Web Dashboard** (FastAPI) and an overhauled, glassmorphic **Streamlit App**.

---

## 🚀 Key Features

*   **Multimodal OCR Pipeline**: PaddleOCR with angle classification and automatic fallback to Tesseract-OCR for high-reliability text extraction.
*   **LaTeX Extraction**: Region-based image cropping and pix2tex LaTeX symbol recovery.
*   **spaCy Normalization**: Advanced linguistic processing including tokenization, lemmatization, and OCR error-fixing frameworks.
*   **Token Alignment Viewer**: High-fidelity sequence matcher highlighting MATCH, MISMATCH, INSERTION, and DELETION operations.
*   **Symbolic Math Verification**: Deep algebraic checking using **SymPy** to test mathematical equivalence (handles variables, coefficients, and formats dynamically).
*   **Modern SaaS Web Dashboard**: Stunning, glowing dark-theme single page app featuring interactive file drag-and-drop, dynamic SVG metric meters, filterable diff timelines, canvas overlays, and reporting exports.
*   **Polished Streamlit Interface**: Beautiful custom CSS dark mode overrides and glassmorphism card widgets.

---

## 📐 System Architecture

```
                  ┌──────────────────────────────┐
                  │ Teacher & Student Sheets     │
                  └──────────────┬───────────────┘
                                 │
                                 ▼
                  ┌──────────────────────────────┐
                  │     PaddleOCR + Tesseract    │
                  └──────────────┬───────────────┘
                                 │
                                 ▼
                  ┌──────────────────────────────┐
                  │    pix2tex LaTeX Extractor   │
                  └──────────────┬───────────────┘
                                 │
                                 ▼
                  ┌──────────────────────────────┐
                  │    spaCy Token Normalizer    │
                  └──────────────┬───────────────┘
                                 │
                 ┌───────────────┴───────────────┐
                 ▼                               ▼
  ┌──────────────────────────────┐  ┌──────────────────────────────┐
  │   SymPy Mathematical Engine  │  │ SequenceMatcher Token Aligner│
  └──────────────┬───────────────┘  └──────────────┬───────────────┘
                 │                               │
                 └───────────────┬───────────────┘
                                 ▼
                  ┌──────────────────────────────┐
                  │  SentenceTransformer Embed   │
                  └──────────────┬───────────────┘
                                 │
                                 ▼
                  ┌──────────────────────────────┐
                  │ Modern Single Page Dashboard │
                  └──────────────────────────────┘
```

---

## 📁 Repository Structure

```
handwriting-comparator/
├── app/
│   ├── static/               # Web SPA Frontend Dashboard
│   │   ├── index.html        # High-Fidelity Structure
│   │   ├── styles.css        # Glassmorphic CSS Styling
│   │   └── app.js            # Frontend State Controller
│   ├── api.py                # FastAPI Backend Server
│   └── streamlit_app.py      # Visually Enhanced Streamlit App
├── src/
│   ├── ocr/                  # OCR Extraction Module
│   ├── latex/                # LaTeX Conversion Module
│   ├── nlp/                  # spaCy Tokenizers & Embeddings
│   ├── math/                 # SymPy Equivalence & Alignments
│   ├── viz/                  # Image Canvas Highlight Drawers
│   ├── utils/                # Constants, Structures & Loggers
│   ├── tests/                # Unit & Integration Suites
│   └── pipeline.py           # Core Processing Orchestrator
├── scripts/
│   ├── gen_synthetic_samples.py  # Image Generator helper
│   └── push_to_github.sh     # Interactive GitHub Uploader
├── Dockerfile                # CPU-Optimized Container Build
├── requirements.txt          # API, Engine & Test Dependencies
└── README.md                 # Project Documentation
```

---

## 🛠️ Setup & Installation

### Prerequisite System Packages
Ensure Tesseract OCR is installed on your OS:
*   **macOS**: `brew install tesseract`
*   **Ubuntu/Linux**: `sudo apt-get install tesseract-ocr`

### 1. Set Up Virtual Environment & Dependencies
```bash
# Clone the repository locally
cd handwriting-comparator

# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows use `.venv\Scripts\activate`

# Install core and API dependencies
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm
```

### 2. Generate Synthetic Sheet Samples (Testing)
If you don't have sample sheets ready, generate highly detailed synthetic teacher/student pairs:
```bash
python scripts/gen_synthetic_samples.py
```

### 3. Run the Automated Test Suite
Ensure all 19 unit & integration tests pass cleanly:
```bash
pytest src/tests/ -v
```

---

## 💻 Running the Interfaces

### Interface A: Premium Web Dashboard (Recommended)
Launches the high-performance FastAPI server and gorgeous modern HTML/CSS/JS frontend dashboard:
```bash
python app/api.py
```
Open your browser and navigate to: **`http://localhost:8000`**

### Interface B: Overhauled Streamlit App
Launches the custom styled Streamlit interface:
```bash
streamlit run app/streamlit_app.py
```
Open your browser and navigate to: **`http://localhost:8501`**

---

## 🔌 API Endpoints Reference

The FastAPI server exposes endpoint hooks to consume the handwriting comparator pipeline programmatically:

### `POST /api/compare`
Upload two answer sheet files to compare their structures.

*   **Content-Type**: `multipart/form-data`
*   **Payload**:
    *   `teacher_image`: File (Reference Sheet Key)
    *   `student_image`: File (Submitted Sheet)
    *   `use_spacy`: Boolean (Optional, default `false`)
    *   `ocr_threshold`: Float (Optional, default `0.5`)
    *   `semantic_threshold`: Float (Optional, default `0.7`)

*   **Response (`200 OK`)**:
```json
{
  "success": true,
  "semantic_similarity": 0.88,
  "is_semantic_pass": true,
  "token_match_rate": 0.90,
  "token_stats": {
    "total_teacher": 10,
    "total_student": 10,
    "matches": 9,
    "mismatches": 1,
    "insertions": 0,
    "deletions": 0,
    "match_rate": 0.90
  },
  "math_equivalence": {
    "is_equivalent": true,
    "teacher_expr": "x**2 + 2*x + 1",
    "student_expr": "(x + 1)**2",
    "error": null
  },
  "token_diffs": [
    {
      "operation": "match",
      "teacher_token": "x^2",
      "student_token": "x^2"
    }
  ],
  "annotated_image": "data:image/png;base64,iVBORw0KGgo..."
}
```

---

## 🚀 Pushing to GitHub (1-Click Deploy)

We have created an interactive terminal automation script to push your local repository to your newly created remote GitHub repo:

```bash
# Run the deployment helper
./scripts/push_to_github.sh
```

Follow the step-by-step instructions displayed inside the terminal to stage, commit, and link your code to your GitHub account!

---

## 📝 License
Distributed under the MIT License. See [LICENSE](LICENSE) for more information.
