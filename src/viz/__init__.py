"""Image annotation and visualization."""

import cv2
import numpy as np
from typing import List
from pathlib import Path

from ..utils.logger import setup_logger
from ..utils.constants import (
    COLOR_MATCH, COLOR_MISMATCH, COLOR_INSERTION, 
    COLOR_DELETION, ANNOTATION_LINE_WIDTH, 
    ANNOTATION_FONT_SIZE, ANNOTATION_FONT_THICKNESS
)
from ..utils.data_structures import TokenDiff

logger = setup_logger(__name__)


class ImageAnnotator:
    """Annotate images with token diffs and bounding boxes."""
    
    @staticmethod
    def annotate_with_diffs(
        image: np.ndarray,
        diffs: List[TokenDiff]
    ) -> np.ndarray:
        """
        Annotate image with colored bounding boxes for token diffs.
        
        Args:
            image: Input image (RGB format)
            diffs: List of TokenDiff objects
            
        Returns:
            Annotated image
        """
        annotated = image.copy()
        
        # Color mapping
        color_map = {
            'match': COLOR_MATCH,
            'mismatch': COLOR_MISMATCH,
            'insertion': COLOR_INSERTION,
            'deletion': COLOR_DELETION,
        }
        
        for diff in diffs:
            # Annotate student side (where we have bboxes)
            if diff.student_bbox is not None:
                color = color_map.get(diff.operation, COLOR_MISMATCH)
                annotated = ImageAnnotator._draw_bbox(
                    annotated,
                    diff.student_bbox,
                    color,
                    diff.operation,
                    diff.student_token or diff.teacher_token
                )
        
        return annotated
    
    @staticmethod
    def _draw_bbox(
        image: np.ndarray,
        bbox: np.ndarray,
        color: tuple,
        operation: str,
        label: str = ""
    ) -> np.ndarray:
        """Draw a bounding box on image."""
        image_copy = image.copy()
        
        try:
            # Convert bbox to integer coordinates
            pts = bbox.astype(np.int32)
            
            # Draw polygon
            cv2.polylines(
                image_copy, [pts], True, color,
                thickness=ANNOTATION_LINE_WIDTH
            )
            
            # Draw label
            if label:
                # Get top-left corner for text
                tl = tuple(pts[0])
                cv2.putText(
                    image_copy,
                    label[:20],  # Limit label length
                    tl,
                    cv2.FONT_HERSHEY_SIMPLEX,
                    ANNOTATION_FONT_SIZE,
                    color,
                    ANNOTATION_FONT_THICKNESS
                )
        except Exception as e:
            logger.warning(f"Error drawing bbox: {e}")
        
        return image_copy
    
    @staticmethod
    def create_side_by_side(
        teacher_image: np.ndarray,
        student_annotated: np.ndarray
    ) -> np.ndarray:
        """
        Create side-by-side comparison of teacher and student images.
        
        Args:
            teacher_image: Teacher's original image
            student_annotated: Student's annotated image
            
        Returns:
            Side-by-side composite image
        """
        # Ensure same height
        h_teacher, w_teacher = teacher_image.shape[:2]
        h_student, w_student = student_annotated.shape[:2]
        
        max_h = max(h_teacher, h_student)
        
        # Resize if needed
        if h_teacher != max_h:
            scale = max_h / h_teacher
            w_teacher = int(w_teacher * scale)
            teacher_image = cv2.resize(teacher_image, (w_teacher, max_h))
        
        if h_student != max_h:
            scale = max_h / h_student
            w_student = int(w_student * scale)
            student_annotated = cv2.resize(student_annotated, (w_student, max_h))
        
        # Create composite
        composite = np.hstack([teacher_image, student_annotated])
        
        return composite
    
    @staticmethod
    def save_image(image: np.ndarray, output_path: str) -> None:
        """Save annotated image."""
        # Convert RGB to BGR for OpenCV
        image_bgr = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        cv2.imwrite(output_path, image_bgr)
        logger.info(f"Saved annotated image to {output_path}")
    
    @staticmethod
    def draw_legend(image: np.ndarray) -> np.ndarray:
        """Add legend to image."""
        legend_items = [
            ('Match', COLOR_MATCH),
            ('Mismatch', COLOR_MISMATCH),
            ('Insert', COLOR_INSERTION),
            ('Delete', COLOR_DELETION),
        ]
        
        image_copy = image.copy()
        h, w = image.shape[:2]
        
        legend_y = 20
        legend_x = w - 150
        
        for i, (label, color) in enumerate(legend_items):
            y = legend_y + i * 25
            
            # Draw color box
            cv2.rectangle(image_copy, (legend_x, y), (legend_x + 20, y + 15), color, -1)
            
            # Draw text
            cv2.putText(
                image_copy, label,
                (legend_x + 25, y + 12),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.4, (255, 255, 255), 1
            )
        
        return image_copy
