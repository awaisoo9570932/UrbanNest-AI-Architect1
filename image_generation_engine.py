"""Photorealistic exterior generation adapter with local Matplotlib fallback."""
from urllib.parse import quote
import requests
from PIL import Image
from io import BytesIO
from architectural_engine import create_3d_fallback
from config import SETTINGS

STYLES = [
    ("Modern Minimalist", "modern minimalist luxury Pakistani house, clean geometric facade, premium concrete and glass"),
    ("Contemporary Wood & Glass", "contemporary luxury house facade with teak wood fins, expansive glass, warm architectural lighting"),
    ("Classic Spanish / Royal Villa", "classic Spanish royal villa, arches, elegant balconies, terracotta details, premium stone")
]

def build_prompt(style, plot_marla, floors, budget_tier, color_theme, frontage_ft):
    return (
        f"Photorealistic professional architectural exterior visualization, {style}. "
        f"Designed for a {plot_marla} marla residential plot in Lahore Pakistan, "
        f"exactly {floors} visible floors, frontage approximately {frontage_ft} feet. "
        f"Budget tier {budget_tier}. Exterior palette: {color_theme}. "
        "Plausible Pakistani urban context, realistic building proportions, structurally plausible facade, "
        "correctly aligned windows, balconies and entrance, premium real materials, natural daylight, "
        "professional architectural photography, eye-level three-quarter front view, ultra realistic, "
        "no text, no watermark, no extra floors."
    )

def generate_exterior(style, plot_marla, floors, budget_tier, color_theme, frontage_ft, timeout=None):
    prompt=build_prompt(style,plot_marla,floors,budget_tier,color_theme,frontage_ft)
    if SETTINGS.image_provider == "pollinations":
        url="https://image.pollinations.ai/prompt/"+quote(prompt, safe="")
        try:
            response=requests.get(url, timeout=timeout or SETTINGS.image_timeout_seconds,
                                  headers={"User-Agent":"UrbanNestAIArchitect/2.0"})
            response.raise_for_status()
            image=Image.open(BytesIO(response.content)).convert("RGB")
            return {"image":image,"source":"Pollinations AI","prompt":prompt,"fallback":False}
        except Exception as exc:
            fallback=create_3d_fallback(floors,color_theme,frontage_ft)
            return {"image":Image.open(fallback).convert("RGB"),"source":f"Local 3D fallback ({type(exc).__name__})",
                    "prompt":prompt,"fallback":True}
    fallback=create_3d_fallback(floors,color_theme,frontage_ft)
    return {"image":Image.open(fallback).convert("RGB"),"source":"Local 3D fallback (provider disabled)",
            "prompt":prompt,"fallback":True}
