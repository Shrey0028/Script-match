"""Main Streamlit application for handwriting comparison."""

import streamlit as st
import numpy as np
import json
from pathlib import Path
from io import BytesIO
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.pipeline import HandwritingComparatorPipeline
from src.utils.image_utils import save_image, load_image
from src.viz import ImageAnnotator
import cv2


@st.cache_resource
def load_pipeline():
    """Load and cache the comparison pipeline."""
    return HandwritingComparatorPipeline(use_spacy=False)


def main():
    """Main Streamlit app."""
    st.set_page_config(
        page_title="Handwriting Comparator",
        page_icon="📝",
        layout="wide"
    )
    
    # Inject premium CSS
    st.markdown("""
        <style>
        /* Import Outfit & Inter fonts */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Outfit:wght@400;500;600;700;800&display=swap');
        
        /* Apply fonts */
        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }
        
        h1, h2, h3, h4, h5, h6 {
            font-family: 'Outfit', sans-serif;
            font-weight: 700;
        }
        
        /* Dark Gradient App Background */
        .stApp {
            background: radial-gradient(circle at 10% 20%, #09090b 0%, #111115 100%);
            color: #fafafa;
        }
        
        /* Sleek Sidebar styling */
        [data-testid="stSidebar"] {
            background-color: rgba(20, 20, 23, 0.7);
            backdrop-filter: blur(12px);
            border-right: 1px solid rgba(255, 255, 255, 0.05);
        }
        
        /* Glassmorphic Cards for standard elements */
        div[data-testid="stMetric"] {
            background: rgba(255, 255, 255, 0.02);
            backdrop-filter: blur(8px);
            border: 1px solid rgba(255, 255, 255, 0.06);
            border-radius: 12px;
            padding: 1rem !important;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
            transition: all 0.3s ease;
        }
        
        div[data-testid="stMetric"]:hover {
            transform: translateY(-2px);
            border-color: rgba(99, 102, 241, 0.3);
            background: rgba(255, 255, 255, 0.03);
        }
        
        /* Premium primary button styling */
        .stButton>button {
            background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%);
            color: white;
            font-weight: 600;
            border: none;
            border-radius: 10px;
            box-shadow: 0 4px 15px rgba(99, 102, 241, 0.3);
            transition: all 0.3s ease;
            width: 100%;
        }
        
        .stButton>button:hover {
            transform: translateY(-1px);
            box-shadow: 0 6px 20px rgba(99, 102, 241, 0.4);
            border: none;
            color: white;
        }
        
        /* File Upload fields background */
        [data-testid="stFileUploader"] {
            border: 1px dashed rgba(255, 255, 255, 0.1);
            background: rgba(255, 255, 255, 0.01);
            border-radius: 12px;
            padding: 0.5rem;
        }
        
        /* Expander headers */
        .streamlit-expanderHeader {
            background-color: rgba(255, 255, 255, 0.01) !important;
            border-bottom: 1px solid rgba(255, 255, 255, 0.05) !important;
        }
        
        /* Customize scrollbar */
        ::-webkit-scrollbar {
            width: 8px;
            height: 8px;
        }
        ::-webkit-scrollbar-track {
            background: #09090b;
        }
        ::-webkit-scrollbar-thumb {
            background: #27272a;
            border-radius: 99px;
        }
        ::-webkit-scrollbar-thumb:hover {
            background: #3f3f46;
        }
        </style>
    """, unsafe_allow_html=True)
    
    st.title("📝 Handwritten Math Answer Comparator")
    st.markdown("""
    Compare a teacher's handwritten math answer with a student's handwritten answer.
    The system performs OCR, LaTeX extraction, token alignment, and semantic analysis.
    """)
    
    # Sidebar for parameters
    st.sidebar.header("⚙️ Parameters")
    
    with st.sidebar.expander("Processing Options", expanded=True):
        use_spacy = st.checkbox("Use spaCy for NLP", value=False, help="More accurate but slower")
        max_size = st.slider("Max image size", 512, 4096, 2048, 256)
    
    with st.sidebar.expander("Confidence Thresholds"):
        ocr_threshold = st.slider("OCR confidence", 0.0, 1.0, 0.5, 0.05)
        semantic_threshold = st.slider("Semantic similarity threshold", 0.0, 1.0, 0.7, 0.05)
    
    # Main content
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("👨‍🏫 Teacher's Answer")
        teacher_file = st.file_uploader("Upload teacher image", type=['jpg', 'png', 'jpeg'], key="teacher")
        if teacher_file:
            teacher_image = load_image(BytesIO(teacher_file.getvalue()))
            st.image(teacher_image, use_column_width=True)
    
    with col2:
        st.subheader("👨‍🎓 Student's Answer")
        student_file = st.file_uploader("Upload student image", type=['jpg', 'png', 'jpeg'], key="student")
        if student_file:
            student_image = load_image(BytesIO(student_file.getvalue()))
            st.image(student_image, use_column_width=True)
    
    # Process button
    if st.button("🔍 Compare Answers", type="primary", use_container_width=True):
        if teacher_file and student_file:
            with st.spinner("Processing images..."):
                try:
                    # Save temporary files
                    import tempfile
                    with tempfile.TemporaryDirectory() as tmpdir:
                        teacher_path = Path(tmpdir) / "teacher.png"
                        student_path = Path(tmpdir) / "student.png"
                        
                        with open(teacher_path, 'wb') as f:
                            f.write(teacher_file.getvalue())
                        with open(student_path, 'wb') as f:
                            f.write(student_file.getvalue())
                        
                        # Load pipeline
                        pipeline = load_pipeline()
                        
                        # Run comparison
                        result = pipeline.compare(str(teacher_path), str(student_path))
                        
                        # Display results
                        st.success("✅ Comparison completed!")
                        
                        # Results in tabs
                        tab1, tab2, tab3, tab4 = st.tabs(
                            ["📊 Metrics", "🔤 Token Diff", "🖼️ Visualization", "💾 Download"]
                        )
                        
                        with tab1:
                            st.subheader("Comparison Metrics")
                            
                            col1, col2, col3 = st.columns(3)
                            
                            with col1:
                                st.metric(
                                    "Semantic Similarity",
                                    f"{result.semantic_similarity:.2%}",
                                    delta="High" if result.semantic_similarity > semantic_threshold else "Low"
                                )
                            
                            with col2:
                                stats = pipeline.token_aligner.get_diff_statistics(result.token_diffs)
                                st.metric(
                                    "Token Match Rate",
                                    f"{stats['match_rate']:.1%}",
                                    delta=f"{stats['matches']} matches"
                                )
                            
                            with col3:
                                if result.math_equivalence:
                                    equiv = "✅ Equivalent" if result.math_equivalence.is_equivalent else "❌ Not Equivalent"
                                    st.metric("Math Equivalence", equiv)
                                else:
                                    st.metric("Math Equivalence", "N/A")
                            
                            # Detailed stats
                            st.write("**Token Statistics:**")
                            st.json(stats)
                            
                            if result.math_equivalence:
                                st.write("**Math Equivalence Details:**")
                                st.json({
                                    "teacher_expr": result.math_equivalence.teacher_expr,
                                    "student_expr": result.math_equivalence.student_expr,
                                    "is_equivalent": result.math_equivalence.is_equivalent,
                                    "error": result.math_equivalence.error,
                                })
                        
                        with tab2:
                            st.subheader("Token Alignment Details")
                            
                            # Create table of diffs
                            diff_data = []
                            for diff in result.token_diffs:
                                diff_data.append({
                                    "Operation": diff.operation.upper(),
                                    "Teacher": diff.teacher_token or "—",
                                    "Student": diff.student_token or "—",
                                })
                            
                            if diff_data:
                                st.dataframe(diff_data, use_container_width=True)
                            else:
                                st.info("No token differences found")
                        
                        with tab3:
                            st.subheader("Annotated Student Answer")
                            
                            # Annotate image
                            annotated = pipeline.annotate(str(student_path), result.token_diffs)
                            annotated_with_legend = ImageAnnotator.draw_legend(annotated)
                            
                            st.image(annotated_with_legend, use_column_width=True)
                            
                            st.markdown("""
                            **Legend:**
                            - 🟢 Green: Matching tokens
                            - 🔴 Red: Mismatched tokens
                            - 🟠 Orange: Inserted tokens
                            - 🟣 Magenta: Deleted tokens
                            """)
                        
                        with tab4:
                            st.subheader("Download Results")
                            
                            # JSON download
                            json_data = result.to_dict()
                            json_str = json.dumps(json_data, indent=2, default=str)
                            st.download_button(
                                label="📥 Download JSON Report",
                                data=json_str,
                                file_name="comparison_result.json",
                                mime="application/json",
                                use_container_width=True
                            )
                            
                            # Image download
                            annotated_bgr = cv2.cvtColor(annotated_with_legend, cv2.COLOR_RGB2BGR)
                            _, img_bytes = cv2.imencode('.png', annotated_bgr)
                            st.download_button(
                                label="🖼️ Download Annotated Image",
                                data=img_bytes.tobytes(),
                                file_name="annotated_student.png",
                                mime="image/png",
                                use_container_width=True
                            )
                
                except Exception as e:
                    st.error(f"❌ Error during comparison: {str(e)}")
                    st.exception(e)
        else:
            st.warning("⚠️ Please upload both teacher and student images")
    
    # Footer
    st.divider()
    st.markdown("""
    ---
    **About this tool:** This application uses advanced computer vision and NLP techniques to compare
    handwritten mathematical answers. It performs OCR, LaTeX extraction, token alignment, and semantic analysis
    to provide comprehensive feedback on student responses.
    
    **Limitations:** 
    - Works best with clear, legible handwriting
    - Mathematical notation must be reasonably standard
    - Performance depends on image quality
    """)


if __name__ == "__main__":
    main()
