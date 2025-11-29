# server/voice_module.py
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def generate_voice_openai(text, output_path):
    print("🎤 Translating text to Hindi...")

    try:
        translation_prompt = f"""
Translate the following narration into smooth, cinematic Hindi.
Keep the emotional pacing natural for a storytelling voiceover.
Do NOT shorten or change meaning.

Text:
{text}
"""

        # ---- Translation to Hindi ----
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an expert Hindi storyteller."},
                {"role": "user", "content": translation_prompt}
            ],
            temperature=0.7
        )

        translated = resp.choices[0].message.content.strip()
        print("✔ Hindi translation completed")

        # ---- TTS Generation ----
        print("🎧 Generating Hindi voice...")

        speech = client.audio.speech.create(
            model="gpt-4o-mini-tts",
            voice="verse",   # ✔ BEST supported voice for Hindi
            input=translated
        )

        # ---- SAVE AUDIO (IMPORTANT: speech.read()) ----
        with open(output_path, "wb") as f:
            f.write(speech.read())  # <-- FIXED

        print("✔ Audio saved successfully:", output_path)

    except Exception as e:
        print("❌ Hindi TTS Error:", e)
        raise
