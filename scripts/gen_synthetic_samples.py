"""Synthetic handwritten math image generator."""

import numpy as np
import cv2
from pathlib import Path
import random
from PIL import Image, ImageDraw, ImageFont


def generate_synthetic_image(text: str, output_path: Path) -> None:
    """
    Generate a synthetic handwritten-style image with text.
    
    Args:
        text: Text to render
        output_path: Path to save the image
    """
    # Create a white image
    width, height = 600, 400
    image = Image.new('RGB', (width, height), color='white')
    draw = ImageDraw.Draw(image)
    
    # Try to use a nice font, fall back to default
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Courier.dfont", 40)
    except:
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 40)
        except:
            font = ImageFont.load_default()
    
    # Add some noise for handwritten appearance
    pixels = image.load()
    for _ in range(1000):
        x = random.randint(0, width - 1)
        y = random.randint(0, height - 1)
        # Random light gray noise
        noise = random.randint(240, 255)
        pixels[x, y] = (noise, noise, noise)
    
    # Draw text
    position = (50, height // 2 - 50)
    draw.text(position, text, fill='black', font=font)
    
    # Add slight rotation for handwritten effect
    angle = random.uniform(-2, 2)
    image = image.rotate(angle, expand=False, fillcolor='white')
    
    # Save
    image.save(output_path)
    print(f"Generated: {output_path}")


def generate_dataset(output_dir: Path = Path("data/sample_inputs")) -> None:
    """Generate sample synthetic images for testing."""
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Teacher answers
    teacher_expressions = [
        "x = 5",
        "2x + 3 = 11",
        "√16 = 4",
        "x² - 4 = 0",
        "∫ 2x dx = x²",
    ]
    
    # Student answers (some correct, some with errors)
    student_responses = [
        # Correct
        [("x = 5", "correct")],
        [("2x + 3 = 11", "correct"), ("2x = 8", "correct"), ("x = 4", "correct")],
        [("√16 = 4", "correct")],
        [("x² - 4 = 0", "correct"), ("(x-2)(x+2) = 0", "correct")],
        [("∫ 2x dx = x²", "correct")],
        
        # With errors
        [("x = 6", "incorrect_value")],
        [("2x + 3 = 11", "correct"), ("2x = 9", "error"), ("x = 4.5", "incorrect")],
        [("√16 = 5", "incorrect_value")],
        [("x² - 4 = 0", "correct"), ("(x-2)(x+2) = 0", "correct"), ("x = 2", "incomplete")],
        [("∫ 2x dx = x² + C", "minor_difference")],
    ]
    
    # Generate teacher samples
    for i, expr in enumerate(teacher_expressions):
        path = output_dir / f"teacher_{i}.png"
        generate_synthetic_image(expr, path)
    
    # Generate student samples
    for teacher_idx, student_list in enumerate(student_responses):
        for resp_idx, (student_expr, label) in enumerate(student_list):
            filename = f"student_{teacher_idx}_{resp_idx}_{label}.png"
            path = output_dir / filename
            generate_synthetic_image(student_expr, path)
    
    print(f"Generated {len(teacher_expressions)} teacher images")
    print(f"Generated {sum(len(s) for s in student_responses)} student images")


if __name__ == "__main__":
    generate_dataset()
