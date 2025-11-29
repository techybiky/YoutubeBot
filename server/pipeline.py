# server/pipeline.py
import os
import hashlib
from pathlib import Path
from dotenv import load_dotenv
from PIL import Image

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
load_dotenv(os.path.join(ROOT_DIR, ".env"))

from server.script_module import generate_story_script, split_script_to_scenes
from server.image_module import generate_image_with_dalle, build_prompt_for_scene
from server.voice_module import generate_voice_openai
from server.video_module import assemble_video_from_scenes
from server.upload_module import get_authenticated_service, upload_video
from server.state_manager import StateManager


OUTPUT_BASE = os.getenv("OUTPUT_DIR", os.path.join(ROOT_DIR, "output"))


def run_pipeline(
    topic=None,
    approx_seconds=60,
    upload=False,
    manual_script=None,
    manual_images_folder=None,
    youtube_title=None
):

    # Create stable folder using hash
    key = (topic or manual_script or "manual").lower()
    topic_hash = hashlib.md5(key.encode()).hexdigest()[:10]
    run_dir = os.path.join(OUTPUT_BASE, topic_hash)

    os.makedirs(run_dir, exist_ok=True)
    images_dir = os.path.join(run_dir, "images")
    audio_dir = os.path.join(run_dir, "audio")
    os.makedirs(images_dir, exist_ok=True)
    os.makedirs(audio_dir, exist_ok=True)

    state = StateManager(run_dir)

    # -----------------------------------------
    # 1) SCRIPT HANDLING
    # -----------------------------------------
    if manual_script:
        print("📄 Using manual script:", manual_script)
        with open(manual_script, "r", encoding="utf-8") as f:
            script = f.read()
        script_path = manual_script
    else:
        if not state.get().get("script_done"):
            print("📝 Generating script...")
            script = generate_story_script(topic, approx_seconds)

            script_path = os.path.join(run_dir, "script.txt")
            with open(script_path, "w", encoding="utf-8") as f:
                f.write(script)

            state.mark_script_done(script_path)
        else:
            script_path = state.get()["script_path"]
            with open(script_path, "r", encoding="utf-8") as f:
                script = f.read()
            print("✔ Loaded saved script")

    scenes = split_script_to_scenes(script)
    total = len(scenes)

    # -----------------------------------------
    # 2) IMAGE HANDLING
    # -----------------------------------------
    if manual_images_folder:
        print("🖼 Using manual images:", manual_images_folder)
        manual_imgs = sorted([
            os.path.join(manual_images_folder, f)
            for f in os.listdir(manual_images_folder)
            if f.lower().endswith((".jpg", ".png"))
        ])

        if len(manual_imgs) < total:
            raise RuntimeError("Not enough manual images provided")

        image_files = manual_imgs
        for idx, img in enumerate(image_files, start=1):
            state.mark_image_done(idx, img)

    else:
        image_files = []
        for idx, sc in enumerate(scenes, start=1):
            if idx in state.get()["images_done"]:
                print(f"✔ Skipping image {idx} (already exists)")
                image_files.append(state.get()["images_paths"][str(idx)])
                continue

            prompt = build_prompt_for_scene(sc["text"], idx-1, total)
            out_img = os.path.join(images_dir, f"scene_{idx}.jpg")

            print(f"🖼 Generating image {idx}/{total}")
            generate_image_with_dalle(prompt, out_img)

            state.mark_image_done(idx, out_img)
            image_files.append(out_img)

    # -----------------------------------------
    # 3) AUDIO (Hindi)
    # -----------------------------------------
    audio_path = os.path.join(audio_dir, "narration.mp3")

    if not state.get().get("audio_done"):
        print("🔊 Generating Hindi voice...")

        full_text = "\n".join([sc["text"] for sc in scenes])
        generate_voice_openai(full_text, audio_path)

        for idx in range(1, total+1):
            state.mark_audio_done(idx, audio_path)

    print("✔ Using audio:", audio_path)

    # -----------------------------------------
    # 4) VIDEO
    # -----------------------------------------
    output_video = os.path.join(run_dir, "final_video.mp4")

    if not state.get().get("video_done"):
        print("🎬 Assembling vertical video...")
        assemble_video_from_scenes(scenes, image_files, audio_path, output_video)
        state.mark_video_done(output_video)
    else:
        output_video = state.get()["video_path"]
        print("✔ Video exists:", output_video)

    # -----------------------------------------
    # 5) YOUTUBE UPLOAD
    # -----------------------------------------
    if upload:
        print("⏫ Uploading to YouTube...")

        yt = get_authenticated_service()
        title = youtube_title or (topic or "AI Generated Video")
        description = "Auto-generated Hindi storytelling video.\n#Shorts #HindiStory"

        upload_video(yt, output_video, title, description)

    return {
        "script": script_path,
        "images": image_files,
        "audio": audio_path,
        "video": output_video
    }
