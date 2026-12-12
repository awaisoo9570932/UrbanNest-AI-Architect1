"""Core plot vision, Marla conversion and timeline utilities."""
from io import BytesIO
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageDraw

def marla_from_dimensions(length_ft: float, width_ft: float, marla_sqft: float = 225.0):
    if min(length_ft, width_ft, marla_sqft) <= 0:
        raise ValueError("Dimensions and Marla standard must be positive.")
    area = float(length_ft) * float(width_ft)
    return {"area_sqft": area, "marla": area / marla_sqft, "marla_standard_sqft": marla_sqft}

def analyze_plot_image(uploaded_file, reference_length_ft=None, reference_width_ft=None):
    """Create a visual edge overlay; this is not a legal boundary survey."""
    image = Image.open(uploaded_file).convert("RGB")
    image.thumbnail((1200, 900))
    enhanced = ImageEnhance.Contrast(image).enhance(1.7)
    gray = np.asarray(enhanced.convert("L"), dtype=np.float32)
    gy, gx = np.gradient(gray)
    magnitude = np.sqrt(gx * gx + gy * gy)
    threshold = max(float(np.percentile(magnitude, 88)), 18.0)
    edges = magnitude > threshold

    overlay = image.copy()
    pixels = np.asarray(overlay).copy()
    pixels[edges] = [245, 158, 11]
    overlay = Image.fromarray(pixels.astype(np.uint8))
    draw = ImageDraw.Draw(overlay)
    draw.rectangle((2, 2, overlay.width-3, overlay.height-3), outline=(245,158,11), width=3)

    edge_density = float(edges.mean())
    # Heuristic visual-clearance indicator only; not a geotechnical or land survey result.
    clearance = float(np.clip(100 - edge_density * 180, 0, 100))
    quality = float(np.clip(100 - np.std(gray) / 2.5, 0, 100))
    area_info = None
    if reference_length_ft and reference_width_ft:
        area_info = marla_from_dimensions(reference_length_ft, reference_width_ft)
    return {
        "original": image,
        "overlay": overlay,
        "clearance_score": round(clearance, 1),
        "image_quality_score": round(quality, 1),
        "edge_density": round(edge_density, 4),
        "area": area_info,
        "warning": "Photo-based edges are visual hints only. Confirm plot boundaries and dimensions with an approved survey."
    }

def estimate_timeline(floors, covered_area_sqft, standard, labour_factor=1.0, complexity=1.0,
                      basement=False, weather_buffer=1.0):
    if floors < 1 or covered_area_sqft <= 0:
        raise ValueError("Floors and covered area must be positive.")
    base = 2.0 + floors * 1.7 + (covered_area_sqft / 2500.0) * 1.5
    finish = {"Grey Structure": 0.0, "Standard Finishing": 1.4,
              "A-Class Turnkey": 2.2, "Luxury Finishing": 3.0}.get(standard, 2.0)
    months = (base + finish + (1.5 if basement else 0)) * complexity * weather_buffer / max(labour_factor, 0.5)
    return {"total_months": round(months, 1), "grey_structure_months": round(base * 0.65, 1),
            "finishing_months": round(max(months - base * 0.65, 0), 1)}
