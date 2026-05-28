"""FastAPI API Server for Handwriting Comparator."""

import os
import sys
import tempfile
import base64
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
import cv2

# Add root directory to sys.path
ROOT_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.pipeline import HandwritingComparatorPipeline
from src.utils.data_structures import ComparisonResult

app = FastAPI(
    title="Handwriting Comparator API",
    description="API for OCR, LaTeX extraction, and semantic/math comparison of handwritten sheets",
    version="1.0.0"
)

# Enable CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global cached pipeline
pipeline: Optional[HandwritingComparatorPipeline] = None


def get_pipeline(use_spacy: bool = False) -> HandwritingComparatorPipeline:
    """Load or retrieve the cached pipeline."""
    global pipeline
    if pipeline is None:
        # Load with spaCy=False by default for performance, configurable
        pipeline = HandwritingComparatorPipeline(use_spacy=use_spacy)
    return pipeline


@app.post("/api/compare")
async def compare_images(
    teacher_image: UploadFile = File(...),
    student_image: UploadFile = File(...),
    use_spacy: bool = Form(False),
    ocr_threshold: float = Form(0.5),
    semantic_threshold: float = Form(0.7)
):
    """
    Compare teacher and student answer images.
    Returns comparison metrics, token diffs, math equivalence, and the annotated image in base64.
    """
    # Verify file extensions
    for img_file in [teacher_image, student_image]:
        ext = Path(img_file.filename).suffix.lower()
        if ext not in [".jpg", ".jpeg", ".png"]:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file format: {img_file.filename}. Only PNG, JPG, and JPEG are supported."
            )

    try:
        # Write files to temp directory for pipeline consumption
        with tempfile.TemporaryDirectory() as tmpdir:
            teacher_path = Path(tmpdir) / "teacher.png"
            student_path = Path(tmpdir) / "student.png"

            with open(teacher_path, "wb") as f:
                content = await teacher_image.read()
                f.write(content)

            with open(student_path, "wb") as f:
                content = await student_image.read()
                f.write(content)

            # Get the running pipeline
            pipe = get_pipeline(use_spacy=use_spacy)

            # Run comparison
            result: ComparisonResult = pipe.compare(str(teacher_path), str(student_path))

            # Generate diff statistics
            stats = pipe.token_aligner.get_diff_statistics(result.token_diffs)

            # Annotate image
            annotated_img = pipe.annotate(str(student_path), result.token_diffs)
            
            # Import legend drawer or do it dynamically
            from src.viz import ImageAnnotator
            annotated_with_legend = ImageAnnotator.draw_legend(annotated_img)

            # Encode annotated image as Base64 png
            annotated_bgr = cv2.cvtColor(annotated_with_legend, cv2.COLOR_RGB2BGR)
            _, img_encoded = cv2.imencode('.png', annotated_bgr)
            img_base64 = base64.b64encode(img_encoded.tobytes()).decode('utf-8')

            # Assemble JSON response
            return JSONResponse(content={
                "success": True,
                "semantic_similarity": float(result.semantic_similarity),
                "is_semantic_pass": bool(result.semantic_similarity >= semantic_threshold),
                "token_match_rate": float(stats["match_rate"]),
                "token_stats": stats,
                "math_equivalence": {
                    "is_equivalent": bool(result.math_equivalence.is_equivalent) if result.math_equivalence else None,
                    "teacher_expr": result.math_equivalence.teacher_expr if result.math_equivalence else None,
                    "student_expr": result.math_equivalence.student_expr if result.math_equivalence else None,
                    "error": result.math_equivalence.error if result.math_equivalence else None
                } if result.math_equivalence else None,
                "token_diffs": [
                    {
                        "operation": diff.operation,
                        "teacher_token": diff.teacher_token,
                        "student_token": diff.student_token,
                    }
                    for diff in result.token_diffs
                ],
                "annotated_image": f"data:image/png;base64,{img_base64}"
            })

    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": str(e)}
        )


# Setup static directories to serve the single page frontend dashboard
static_dir = ROOT_DIR / "app" / "static"
static_dir.mkdir(exist_ok=True, parents=True)


@app.get("/")
async def get_index():
    """Serve the index.html landing page/dashboard directly at root."""
    index_file = static_dir / "index.html"
    if not index_file.exists():
        return JSONResponse(
            content={"message": "Frontend static dashboard files are not yet created."}
        )
    return FileResponse(index_file)

# Mount the rest of the static folder (styles, scripts, images)
app.mount("/", StaticFiles(directory=str(static_dir)), name="static")

if __name__ == "__main__":
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
