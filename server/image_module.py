# server/image_module.py
import os
import time
import base64
import json
from openai import OpenAI
from dotenv import load_dotenv
from pathlib import Path
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
load_dotenv(os.path.join(ROOT, ".env"))

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Fallback local image (uploaded earlier)
FALLBACK_SCREENSHOT = os.getenv("SCREENSHOT_PATH", "/mnt/data/077c8d67-ed16-4d98-8bd8-0e2da39d8bb4.png")

# Default size - use square 1024x1024 (supported)
DEFAULT_SIZE = "1024x1024"
MODEL = os.getenv("OPENAI_IMAGE_MODEL", "dall-e-2")  # keep dall-e-2 for OpenAI-only setup

def sanitize_prompt_for_dalle(prompt: str) -> str:
    """
    Clean prompt to avoid sensitive keywords which DALL·E-2 can block.
    This is conservative: replaces violent/graphic keywords.
    """
    blocked = ["ghost", "dead", "corpse", "blood", "gore", "murder", "suicide", "violent"]
    safe = prompt
    for word in blocked:
        safe = safe.replace(word, "mysterious figure")
    # further soften words that might trigger safety:
    safe = safe.replace("haunted", "mysterious")
    return safe

def build_prompt_for_scene(scene_text: str, idx: int, total: int):
    """
    Standard cinematic prompt builder (vertical intent implied).
    """
    return (
        f"Scene {idx+1}/{total}: {scene_text}. "
        "Create a cinematic, vertical-friendly illustration with Indian humour style. "
        "Vibrant lighting, expressive characters, realistic but slightly cartoon-like. "
        "NO text, NO captions, NO watermarks, NO borders. Perfect for YouTube Shorts."
    )

def _log_resp(resp):
    try:
        # safe-short preview of JSON
        j = resp.json()
        preview = json.dumps(j)[:1000]
    except Exception:
        preview = resp.text[:1000]
    print("DEBUG: HTTP status:", resp.status_code)
    print("DEBUG: body preview:", preview)

def generate_image_with_dalle(prompt: str, output_path: str, size: str = DEFAULT_SIZE, max_retries: int = 3):
    """
    Robust image generation:
     - Generates square image (1024x1024)
     - Retries with sanitized prompt if first attempt fails or returns null result
     - Falls back to local screenshot if API fails
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    attempt = 0
    last_exception = None

    while attempt < max_retries:
        attempt += 1
        try:
            used_prompt = prompt if attempt == 1 else sanitize_prompt_for_dalle(prompt)
            print(f"Image attempt {attempt} - prompt preview: {used_prompt[:200]}")

            resp = client.images.generate(
                model=MODEL,
                prompt=used_prompt,
                size=size,
                n=1
            )

            # Defensive checks
            if not hasattr(resp, "data") or not resp.data:
                print("WARN: resp.data empty — logging full HTTP response if available")
                # If the SDK returned a response-like object, attempt to log
                # NOTE: client.images.generate should raise on error normally
                last_exception = RuntimeError("Empty resp.data from images.generate")
                raise last_exception

            b64 = getattr(resp.data[0], "b64_json", None)
            if not b64:
                print("WARN: b64_json is None — the model likely blocked the prompt")
                last_exception = RuntimeError("b64_json is None")
                raise last_exception

            img_bytes = base64.b64decode(b64)
            with open(output_path, "wb") as f:
                f.write(img_bytes)
            print("✔ Image saved:", output_path)
            return output_path

        except Exception as e:
            last_exception = e
            print("Image generation failed:", repr(e))
            # small backoff
            time.sleep(1 + attempt * 0.5)
            continue

    # If all retries failed -> fallback to local screenshot (if exists)
    print("All image retries failed. Falling back to local screenshot if available.")
    if FALLBACK_SCREENSHOT and Path(FALLBACK_SCREENSHOT).exists():
        try:
            print("Using fallback screenshot:", FALLBACK_SCREENSHOT)
            im = Image.open(FALLBACK_SCREENSHOT).convert("RGB")
            # ensure square 1024x1024 for consistency
            im = im.resize((1024, 1024), Image.LANCZOS)
            im.save(output_path, quality=95)
            print("✔ Fallback image saved:", output_path)
            return output_path
        except Exception as e2:
            print("Fallback save failed:", e2)

    # nothing worked — raise the last error for caller to handle
    raise RuntimeError("Image generation failed and no fallback available.") from last_exception
