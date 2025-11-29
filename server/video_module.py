# server/video_module.py

# --- FIX PIL ANTIALIAS REMOVAL ---
import PIL.Image
if not hasattr(PIL.Image, "ANTIALIAS"):
    PIL.Image.ANTIALIAS = PIL.Image.Resampling.LANCZOS

import os
import numpy as np
from moviepy.editor import (
    ImageClip, 
    AudioFileClip, 
    CompositeVideoClip, 
    concatenate_videoclips
)
from PIL import Image, ImageFilter


def create_cinematic_clip(image_path, duration, final_w=1080, final_h=1920):
    """
    Creates a cinematic vertical 9:16 clip with:
    - blurred background that perfectly fills 9:16
    - foreground always fully visible
    - smooth slow zoom-in (Ken Burns)
    """

    img = Image.open(image_path).convert("RGB")

    # ---- BACKGROUND (PERFECT 9:16) ----
    bg_ratio = final_w / final_h
    img_ratio = img.width / img.height

    if img_ratio > bg_ratio:
        # Too wide → crop width
        new_height = img.height
        new_width = int(new_height * bg_ratio)
        offset = (img.width - new_width) // 2
        bg_base = img.crop((offset, 0, offset + new_width, new_height))

    else:
        # Too tall → crop height
        new_width = img.width
        new_height = int(new_width / bg_ratio)
        offset = (img.height - new_height) // 2
        bg_base = img.crop((0, offset, new_width, offset + new_height))

    # Resize & blur
    bg = bg_base.resize((final_w, final_h), Image.Resampling.LANCZOS)
    bg = bg.filter(ImageFilter.GaussianBlur(30))

    bg_clip = ImageClip(np.array(bg)).set_duration(duration)

    # ---- FOREGROUND (NO STRETCH, SLOW ZOOM) ----
    fg = img.copy()
    fg.thumbnail((final_w, final_h), Image.Resampling.LANCZOS)

    fg_clip = ImageClip(np.array(fg)) \
        .set_position("center")

    # Add slow zoom: from 100% → 112% over duration
    fg_clip = fg_clip.resize(lambda t: 1 + 0.12 * (t / duration)) \
                     .set_duration(duration)

    # ---- COMPOSITE ----
    final_clip = CompositeVideoClip([bg_clip, fg_clip], size=(final_w, final_h))
    final_clip = final_clip.set_fps(30)

    return final_clip


def assemble_video_from_scenes(scenes, image_files, audio_path, output_video):
    """
    FIXED VERSION:
    - Uses audio duration EXACTLY
    - Uses CFR 30fps (strict)
    - Removes MoviePy desync drift
    - Adds frame-accurate scene timing
    - Avoids zoom timing drift
    """

    print("🎬 Building cinematic vertical video...")

    # -----------------------------
    # LOAD AUDIO (exact duration)
    # -----------------------------
    audio = AudioFileClip(audio_path)
    total_audio_duration = float(audio.duration)

    num_scenes = len(image_files)

    print(f"🎵 Total Audio: {total_audio_duration:.3f}s, Scenes: {num_scenes}")

    # -----------------------------
    # FIX 1: EXACT per-scene duration
    # (Ensures total = audio length precisely)
    # -----------------------------
    per_scene_duration = total_audio_duration / num_scenes

    # Important: Do NOT round this
    # Even tiny rounding changes create drift.

    # -----------------------------
    # BUILD SCENES
    # -----------------------------
    scene_clips = []
    for idx, img_path in enumerate(image_files, start=1):
        print(f"🎞 Creating Scene {idx}/{num_scenes} → {per_scene_duration:.3f}s")
        clip = create_cinematic_clip(img_path, per_scene_duration)
        clip = clip.set_duration(per_scene_duration)
        scene_clips.append(clip)

    # -----------------------------
    # CONCAT CFR + FIX FRAME JUMPS
    # -----------------------------
    final_video = concatenate_videoclips(
        scene_clips,
        method="compose",
        padding=-0.001  # prevents micro-gaps
    )

    # -----------------------------
    # ADD AUDIO (frame aligned)
    # -----------------------------
    final_video = final_video.set_audio(audio)

    # -----------------------------
    # EXPORT (TRUE CFR, NO DRIFT)
    # -----------------------------
    final_video.write_videofile(
        output_video,
        codec="libx264",
        audio_codec="aac",
        fps=30,  # Force constant frame rate
        ffmpeg_params=[
            "-pix_fmt", "yuv420p",
            "-vf", "fps=30",       # true CFR lock
            "-vsync", "cfr",       # constant frame rate
            "-g", "30",            # exact keyframe interval
            "-movflags", "+faststart"
        ],
        threads=4
    )

    print("✔ Saved video:", output_video)
